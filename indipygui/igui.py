
import pathlib, queue, threading, asyncio, logging

from indipyclient.queclient import QueClient

import customtkinter

from . import startsc, devicesc


logger = logging.getLogger()
logger.addHandler(logging.NullHandler())




version = "0.0.2"



class IPyGui():
    """An INDI GUI client."""

    def __init__(self, host="localhost", port=7624, blobfolder=None):
        """host and port are the INDI server to initially connect to. If blobfolder is None,
           then BLOBs will not be received from the server, if given a directory path then
           incoming BLOBs will be saved there.
           All these can also be changed by the user as options in the GUI"""
        self.indihost = host
        self.indiport = port
        if blobfolder:
            bf = pathlib.Path(blobfolder).expanduser().resolve()
            if bf.is_dir():
                self._blobfolder = bf
            else:
                self._blobfolder = None
        else:
            self._blobfolder = None

        # create two queues, these will be used to communicateto a QueClient instance
        # provided by indipyclient.queclient.

        # rxque giving received data
        self._rxque = queue.Queue(maxsize=4)
        # txque transmit data
        self._txque = queue.Queue(maxsize=4)

        # An INDI QueClient will be created in a thread when rungui is called
        # initially setting the attributes to None
        self.qclient = None
        self._clientthread = None

        # create a tkinter app
        self.app = customtkinter.CTk()
        self.app.title(f"indipygui version {version}")

        # self.sc will be an object holding the main startscreen, created when rungui is called
        self.sc = None

        # This dictionary will be a dictionary of devicename:devicesc, created as device objects
        # are made as the user chooses a button to open a device window.
        self.devicewindows = {}

        # This is updated with the latest INDI client snapshot, provided as events are received
        # in self._rxque
        self.snapshot = None



    def newconnection(self):
        """Creates a new instance of QueClient stored in self.qclient.
           Runs the qclient in a thread, and informs the start self.sc object of the connection, which
           does not necessarily mean the connection to the INDI server is successful, just that
           connectivity is enabled."""

        if self._clientthread is None or not self._clientthread.is_alive():
            self.qclient = QueClient(self._txque, self._rxque, self.indihost, self.indiport, self._blobfolder)
            self._clientthread = threading.Thread(target=asyncio.run, args=(self.qclient.asyncrun(),))
            self._clientthread.start()
            self.sc.set_connected()


    def send_data(self, data):
        "Send data down self._txque, the data must be formatted as required by the queclient"
        # note printing data here is a good way of seeing what instructions are being sent
        self._txque.put(data)


    def closeconnection(self):
        """Shut down the connection, tells self.sc that connectivity is disabled
           Closes any device windows."""
        # Send a None value to shut down the queclient
        self.send_data(None)
        # and wait for the clientthread to stop
        if self._clientthread is not None and self._clientthread.is_alive():
            self._clientthread.join()
            self.qclient = None
            # show status as disconnected on the start screen
            self.sc.set_disconnected()
            self.sc.add_message("Client disconnected")
            # as there are no devices instruct self.sc to clear out its list of devices
            # shown as buttons on the initial start screen
            self.sc.clear_devices()
            for dsc in self.devicewindows.values():
                if dsc.devicewin.winfo_exists():
                    dsc.devicewin.destroy()
            self.devicewindows.clear()


    def _set_blobfolder(self, blobfolder):
        "Sets the blobfolder, including setting it into the queclient"
        self._blobfolder = blobfolder
        if self.qclient is not None:
            self.qclient.BLOBfolder = blobfolder

    def _get_blobfolder(self):
        return self._blobfolder

    blobfolder = property(fget=_get_blobfolder, fset=_set_blobfolder)

    def rungui(self):
        "Create INDI QueClient and run it in a thread Make the StartScreen and run the gui app"

        # Set the app initial window 
        self.app.geometry("1000x600")

        # create the startscreen, including this object as an argument, so the attributes
        # are available to the startscreen
        self.sc = startsc.StartScreen(self)

        # run the queclient in its own thread
        self.newconnection()

        # start checking the rxque
        self.readrxque()

        self.app.mainloop()

        # When the gui loop ends, close the connection
        self._txque.put(None)

        # wait for the queclient thread to end
        if self._clientthread is not None and self._clientthread.is_alive():
            self._clientthread.join()


    def open_devicesc(self, devicename):
        """Called when a device button is pressed, either create a DeviceScreen object
           or if a device window is already being displayed, gives it focus"""
        if devicename not in self.devicewindows or not self.devicewindows[devicename].devicewin.winfo_exists():
            self.devicewindows[devicename] = devicesc.DeviceScreen(self, devicename)
        else:
            self.devicewindows[devicename].devicewin.lift()
            self.devicewindows[devicename].devicewin.focus()  # if window exists focus it


    def _on_close_devicesc(self, devicename):
        "Called by a user closing a device screen"
        if devicename not in self.devicewindows:
            return
        if self.devicewindows[devicename].devicewin.winfo_exists():
            self.devicewindows[devicename].devicewin.destroy()
        del self.devicewindows[devicename]


    def readrxque(self):
        "Read rxque, this acts on data received by the queclient from the INDI server"
        try:
            event = self._rxque.get_nowait()
        except queue.Empty:
            # and read again after 100ms
            self.app.after(100, self.readrxque)
            return

        # get the latest snapshot from the queclient
        self.snapshot = event.snapshot

        if event.eventtype == "Message":
            if event.devicename is None:
                # Add client message to the startscreen
                self.sc.add_message(self.snapshot.messages[0])
            elif event.devicename in self.devicewindows and self.devicewindows[event.devicename].devicewin.winfo_exists():
                dsc = self.devicewindows[event.devicename]
                # so dsc is the displayed device screen object, update it with the new message
                message = self.snapshot[event.devicename].messages[0]
                dsc.add_message(message)


        elif event.eventtype == "Define" or event.eventtype == "DefineBLOB":
            # Define, get the devicename
            self.sc.add_device(event.devicename)
            if event.devicename in self.devicewindows and self.devicewindows[event.devicename].devicewin.winfo_exists():
                dsc = self.devicewindows[event.devicename]
                # so dsc is the displayed device screen object, update it with the new vector
                dsc.add_vector(event.vectorname)
    

        elif event.eventtype == "Set" or event.eventtype == "SetBLOB":
            if event.devicename in self.devicewindows and self.devicewindows[event.devicename].devicewin.winfo_exists():
                dsc = self.devicewindows[event.devicename]
                # so dsc is the displayed device screen object, update it with the new vector values
                dsc.set_vector(event.vectorname)


        elif event.eventtype == "Delete":
            devicename = event.devicename
            if devicename in self.snapshot:
                device = self.snapshot[devicename]
                if not device.enable:
                    # no vectors exist
                    self.sc.remove_device(devicename)
                    # and shutdown device window if openned
                    if devicename in self.devicewindows:
                        dsc = self.devicewindows[devicename]
                        if dsc.devicewin.winfo_exists():
                            dsc.devicewin.destroy()
                            del self.devicewindows[devicename]
                elif devicename in self.devicewindows:
                    # so device still exists, it must have vectors still enabled
                    dsc = self.devicewindows[devicename]
                    if dsc.devicewin.winfo_exists():
                        # and it has a window open
                        # dsc is the displayed device screen object, update it with this event
                        dsc.del_vector(event.vectorname)
                    
        # and read again after 100ms
        self.app.after(100, self.readrxque)


