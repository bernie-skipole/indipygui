# indipygui

GUI client to connect to an INDI service

INDI defines a protocol for the remote control of instruments.

INDI - Instrument Neutral Distributed Interface.

See https://en.wikipedia.org/wiki/Instrument_Neutral_Distributed_Interface

The INDI protocol defines the format of the data sent, such as light, number, text, switch or BLOB (Binary Large Object). The client is general purpose, taking the format of switches, numbers etc., from the protocol.

indipygui uses the tkinter package, which most Python distributions include, but some, such as Debian do not. As it is a system package it cannot be installed from PyPI. If using Debian, or Debian derived distributions you may need to install tkinter with:

sudo apt install python3-tk

indipygui can be installed from Pypi:

https://pypi.org/project/indipygui

The client is typically run from a virtual environment with

python -m indipygui

The package help is:

    usage: indipygui [options]

    Client to communicate to an INDI service.

    options:
      -h, --help               show this help message and exit
      --port PORT              Port of the INDI server (default 7624).
      --host HOST              Hostname/IP of the INDI server (default localhost).
      --blobfolder BLOBFOLDER  Optional folder where BLOB's will be saved.

      --version    show program's version number and exit

A typical session would look like:

![Terminal screenshot](https://github.com/bernie-skipole/indipygui/raw/main/indipygui.png)


If you want to create your own startup script, importing indipygui gives two objects:

indipygui.version

indipygui.IPyGui(host="localhost", port=7624, blobfolder=None)

If ipygui is your instance of the above class, then to run it call:

ipygui.rungui()

This is a blocking call, and will open the gui window.

This client should work with any INDI service, however associated packages by the same author are:

## indipyserver

A Python INDI server, serves INDI drivers on a port.

https://github.com/bernie-skipole/indipyserver

https://pypi.org/project/indipyserver/

https://indipyserver.readthedocs.io

## indipydriver

Package with classes used to create INDI drivers.

https://github.com/bernie-skipole/indipydriver

https://pypi.org/project/indipydriver

https://indipydriver.readthedocs.io

## indipyweb

Web server and INDI client, connects to an INDI serving port, and serves client pages for connected browsers.

https://github.com/bernie-skipole/indipyweb

https://pypi.org/project/indipyweb

## indipyterm

A terminal based INDI client, connects to an INDI serving port.

https://github.com/bernie-skipole/indipyterm

https://pypi.org/project/indipyterm/

## indipyclient

A Python package providing classes which operate client connectivity to a serving port. Used by indipygui and the above clients.

https://github.com/bernie-skipole/indipyclient

https://pypi.org/project/indipyclient

https://indipyclient.readthedocs.io

