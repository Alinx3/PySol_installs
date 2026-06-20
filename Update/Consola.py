import importlib
import os
import subprocess
import requests
import json

Debug = False

data = {}

Passed = False

with open("Info.json", "r", encoding="utf-8") as Info:
    data = json.load(Info)

if data["User"] and data["User"] != "None":
    while Passed == False:
        Password = input("[Password]>>")
        if Password == data["Password"]:
            Passed = True
            print("Welcome again.. " + data["User"] + ".")
        else:
            print("Wrong password.")

for archivo in os.listdir("Plugins"):
    if archivo.endswith(".py"):
        nombre = archivo[:-3]
        Plugin = importlib.import_module(
            f"Plugins.{nombre}"
        )
        for i in dir(Plugin):
            if not i.startswith("__"):
                if Debug == True:
                    print(i)

Running = True

Posicion = "Main"
PosReal = "Main"
ActPlug = None
ActPlugName = ""

def PrintPlugins():
    for Arch in os.listdir("Plugins"):
        if not Arch.startswith("__"):
            print(Arch[:-3])

def InstallPlugin(nombre):
    try:
        url = "https://api.github.com/repos/Alinx3/PySol_installs/contents/plgPluginsInstallable"

        archivos = requests.get(url).json()

        for archivo in archivos:
            if archivo["name"].lower() == f"{nombre.lower()}.py":
                codigo = requests.get(archivo["download_url"]).text

                with open(
                    f"Plugins/{archivo['name']}",
                    "w",
                    encoding="utf-8"
                ) as f:
                    f.write(codigo)

                print("Installed!")
                return
    except:
        print("An error happened while installing.")

    print("Plugin not found")

def ShowPips():
    try:
        url = "https://api.github.com/repos/Alinx3/PySol_installs/contents/plgPluginsInstallable"

        archivos = requests.get(url).json()

        print("Available:")
        for archivo in archivos:
            if archivo["name"].endswith(".py"):
                print(" -", archivo["name"][:-3])
    except:
        print("Connection error")

def AccesPlugins(Plgname="None"):
    global Posicion
    global ActPlug
    Command = Plgname.startswith("plg ")
    if Command == True:
        Plgname = Plgname.removeprefix("plg ")
        Plgname = Plgname + ".py"
        try: 
            nombre = Plgname[:-3]

            ActPlug = importlib.import_module(
                f"Plugins.{nombre}"
            )
        except:
            print("Cd " + Plgname + " has an possible error or doesnt exist")

def ChangePassword():
    PasswordAct = input("[Password]>>")
    if PasswordAct == data["Password"]:
        NewPassword = input("[New Password]>>")
        data["Password"] = NewPassword
        print("New password loaded! Use <<save>> to commit changes")
    else:
        print("Wrong password")


def AddUser():

    Stop = False
    if data["User"] != "None":
        print("Theres already an user, do you want to change the password?")
        Respuesta = input("[Y/N]>>")

        if Respuesta.lower() == "y":
            ChangePassword()
            Stop = True
        elif Respuesta.lower() == "n":
            Stop = True
    if Stop == True: return
    UserName = input("[Name]>>")
    Pass = 0

    Confirmed = False

    while Confirmed == False:
        Pass = input("[Password>>")
        Confirm = input("[Confirm password]>>")
        if Pass == Confirm:
            Confirmed = True
        else:
            print("passwords didnt match.")

    data["User"] = UserName
    data["Password"] = Pass

    

def SaveData():
    with open("Info.json", "w", encoding="utf-8") as Info:
        json.dump(data, Info, indent=4)

def ProcesarComando(Cmd):

    global ActPlug

    if Cmd == "Update":
        print("You're going to update this console, do you want to continue?")
        SiNo = input("[Y/N]>")
        if SiNo.lower() == "y":
            os.open("UpdatesManager.py")
        elif SiNo.lower() == "n":
            print("Operation canceled!")
        return

    if Cmd.startswith("back"):
        ActPlug = None
        return
    
    if Cmd.startswith("quit"):
        global Running
        Running = False
        return
    
    if Cmd == "cls":
        os.system("cls" if os.name == "nt" else "clear")
        return

    if Cmd.startswith("sv"):
        SaveData()
        return

    if ActPlug:
        try:
            Funcion = getattr(ActPlug, Cmd)
            Funcion()
        except:
            print("Invalid command")
        return

    if Cmd == "user lod":
        AddUser()
        return

    if Cmd == "user changep":
        ChangePassword()
        return
    
    if Cmd == "save":
        SaveData()
        print("Data saved!")
        return


    if Cmd.startswith("plg pysol uninstall "):
        Comnd = Cmd.removeprefix("plg pysol uninstall ")
        Found = False
        for archivo in os.listdir("Plugins"):
            if archivo[:-3] == Comnd:
                Found = True
                os.remove(importlib.import_module(f"Plugins.{archivo[:-3]}").__file__)
                print("Deleted succesfully!\n")
        
        if Found == False:
            print("Didnt found package!\n")

        return

    if Cmd == "plg pysol search":
        ShowPips()
        return
    
    if Cmd.startswith("plg pysol install "):
        for i in os.listdir("Plugins"):
            if i[:-3] == Cmd.removeprefix("plg pysol install "):
                print("Plugin already installed, aborting.\n")
                return

        InstallPlugin(Cmd.removeprefix("plg pysol install "))
        return

    if Cmd.startswith("plg list"):
        PrintPlugins()
        return

    if Cmd.startswith("plg "):
        if ActPlug:
            print("theres already a plugin selected! use 'back' to select another")
            return

        AccesPlugins(Cmd)
        return
    
    if Cmd.startswith("help"):
        try:
            getattr(ActPlug, "Help")()
        except:
            print("""
commands:
plg <<plugin>>: enters a plugin's function.
plg list: Shows the list of plugins.
plg pysol search: Shows the plugins that can be installed.
plg pysol install <<Plugin name>>: Installs the named plugin.

help: Shows plugin's commands.
cls: Clears the screen.

ex <<Command>>: Executes a command from the plugin.
                  
back: Takes you back to last menu
                  
quit: death.
                  """)
        return




while Running == True:
    Act = "/"

    if not ActPlug == None:
        ActPlugName = ActPlug.__name__.split(".")[-1]
    else:
        ActPlugName = ""

    if ActPlugName:
        Act = Act + ActPlugName
    else:
        Act = ""

    PosReal = Posicion + Act

    Comando = input("["+PosReal+"]" + ">>")
    ProcesarComando(Comando)