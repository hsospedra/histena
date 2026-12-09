#!/usr/bin/python3

import tkinter as tk
import sqlite3 as sq 

from tkinter import ttk

import dbAnnot
from dbAnnot import *

import customtkinter as ctk
import tkintermapview


class LocationInsertion (tk.Toplevel):   

    # signal/callback to update person entries
    signalAdded = None
        
    _old_value = ''

    def validate_float(self, var):
        new_value = var.get()
        try:
            new_value == '' or '-' or float(new_value)
            self._old_value = new_value
        except:
            var.set(self._old_value)    

    def __init__(self, parent, initialText):
        super().__init__(parent)
        self.geometry("400x300+800+300")
        self.title("add custom location")

        frame1 = tk.Frame(self)
        frame1.pack(fill=tk.X)

        lbl1 = tk.Label(frame1, text="Name", width=10)
        lbl1.pack(side=tk.LEFT, padx=5, pady=5)
        
        self._locationName = tk.StringVar()
        self._locationName.set(initialText)
        self._locationName.trace_add("write", self.enableEntry)
        
        entry1 = tk.Entry(frame1, textvariable=self._locationName)
        entry1.pack(fill=tk.X, padx=5, expand=True)

        frame2 = tk.Frame(self)
        frame2.pack(fill=tk.X)

        lbl2 = tk.Label(frame2, text="longitude", width=10)
        lbl2.pack(side=tk.LEFT, padx=5, pady=5)

        self._long = tk.StringVar()
        self._long.trace('w', lambda nm, idx, mode, var=self._long: self.validate_float(var))
        entry2 = tk.Entry(frame2, textvariable=self._long)
        entry2.pack(fill=tk.X, padx=5, expand=True)

        frame3 = tk.Frame(self)
        frame3.pack(fill=tk.X)

        lbl3 = tk.Label(frame3, text="latitude", width=10)
        lbl3.pack(side=tk.LEFT, padx=5, pady=5)

        self._lat = tk.StringVar()
        self._lat.trace('w', lambda nm, idx, mode, var=self._lat: self.validate_float(var))
        entry3 = tk.Entry(frame3, textvariable=self._lat)
        entry3.pack(fill=tk.X, padx=5, expand=True)

        frame4 = tk.Frame(self, padx=5, pady=5, borderwidth=1)
        frame4.pack(fill=tk.X, expand=True)
        cancelButton = tk.Button(frame4, text ="cancel",command=self.cancel)
        cancelButton.pack(side=tk.RIGHT)
        self._okButton = tk.Button(frame4, text ="ok",command=self.ok)
        self._okButton.pack(side=tk.RIGHT)
        self._okButton.config(state=tk.DISABLED)

        # check state of ok button
        self.enableEntry(0,0,0)

    def cancel(self):
        self.destroy();

    def ok(self):
        sql = 'INSERT INTO locations (name, lat, long) VALUES (?,?,?)'
        values = (self._locationName.get(), float(self._lat.get()), float(self._long.get()))
        dbAnnot.db.execute(sql, values)
        dbAnnot.conn.commit()

        self.signalAdded()
        self.destroy()

    def enableEntry(self, var, index, mode):
        if self._locationName.get()=="":
            self._okButton.config(state=tk.DISABLED)
        else:
            self._okButton.config(state=tk.NORMAL)


class LocationAnnotation(ctk.CTkToplevel):

    # signal to main window that it needs to update citations
    signalAdd = None
    _ids = {}

    
    def __init__(self, parent, quote):
        super().__init__(parent)
        self.geometry("950x650+300+150")
        self.title("HisTeNa - Locations")

        # Main container
        mainFrame = ctk.CTkFrame(self)
        mainFrame.pack(fill=tk.BOTH, expand=True, padx=14, pady=(14, 8))

        # Left panel: search and location list
        leftFrame = ctk.CTkFrame(mainFrame, width=380)
        leftFrame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
        leftFrame.pack_propagate(False)

        # Right panel: location details
        rightFrame = ctk.CTkFrame(mainFrame)
        rightFrame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Search
        frame1 = ctk.CTkFrame(leftFrame)
        frame1.pack(fill=tk.X, padx=8, pady=8)

        lbl1 = ctk.CTkLabel(frame1, text="Search")
        lbl1.pack(anchor=tk.W, padx=8, pady=(5, 0))

        self._search = tk.StringVar()
        self._search.trace_add("write", self.filterList)

        entry1 = ctk.CTkEntry(frame1, textvariable=self._search)
        entry1.pack(fill=tk.X, padx=8, pady=5)

        addButton = ctk.CTkButton(
            frame1, text="+ Add new", command=self.addNew)
        addButton.pack(fill=tk.X, padx=8, pady=(5, 8))

        # Location list
        frame2 = ctk.CTkFrame(leftFrame)
        frame2.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        lbl2 = ctk.CTkLabel(frame2, text="Entries")
        lbl2.pack(anchor=tk.W, padx=8, pady=5)

        self._entries = tk.Listbox(
            frame2,
            exportselection=False,
            selectmode=tk.SINGLE,
            font=("arial", 12),
            bg="#F4F6F8",
            fg="#202329",
            selectbackground="#B2D4F7",
            selectforeground="#202329",
            borderwidth=0,
            highlightthickness=0)
        
        self._entries.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self._entries.bind('<<ListboxSelect>>', self.select)

        # Right panel place holder
        detailsFrame = ctk.CTkFrame(rightFrame, fg_color="#F4F6F8")
        detailsFrame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        
        # Location details
        detailsLabel = ctk.CTkLabel(
            detailsFrame,
            text="Location details",
            font=ctk.CTkFont(size=16, weight="bold"))
        
        detailsLabel.pack(anchor=tk.W, pady=(0, 10))


        # Custom location form
        self._addFrame = ctk.CTkFrame(detailsFrame)
        self._addFrame.pack(fill=tk.X, pady=(0, 10))

        self._locationName = tk.StringVar()
        self._lat = tk.StringVar()
        self._long = tk.StringVar()

        ctk.CTkLabel(
            self._addFrame, text="Name").pack(anchor=tk.W, padx=10, pady=(8, 0))

        ctk.CTkEntry(
            self._addFrame, textvariable=self._locationName).pack(fill=tk.X, padx=10, pady=5)

        coordinatesFrame = ctk.CTkFrame(
            self._addFrame, fg_color="transparent")
        coordinatesFrame.pack(fill=tk.X, padx=10, pady=5)

        latFrame = ctk.CTkFrame(
            coordinatesFrame, fg_color="transparent")
        latFrame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        ctk.CTkLabel(
            latFrame, text="Latitude").pack(anchor=tk.W)

        ctk.CTkEntry(
            latFrame, textvariable=self._lat).pack(fill=tk.X)

        longFrame = ctk.CTkFrame(
            coordinatesFrame, fg_color="transparent")
        longFrame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        ctk.CTkLabel(
            longFrame, text="Longitude").pack(anchor=tk.W)

        ctk.CTkEntry(
            longFrame, textvariable=self._long).pack(fill=tk.X)

        self._saveButton = ctk.CTkButton(
            self._addFrame,
            text="Save location",
            command=self.saveLocation)
        
        self._saveButton.pack(anchor=tk.E, padx=10, pady=10)

        # Hide the form until Add new is clicked
        self._addFrame.pack_forget()


        # Interactive map
        self._locationMap = tkintermapview.TkinterMapView(
            detailsFrame,
            corner_radius=8)
        
        self._locationMap.pack(
            fill=tk.BOTH,
            expand=True,
            pady=(0, 10))

        # Initial map position: Barcelona
        self._locationMap.set_position(41.3874, 2.1686)
        self._locationMap.set_zoom(12)

        # Select a point by clicking on the map
        self._locationMap.add_left_click_map_command(
            self.selectMapPosition)

        # Selected coordinates
        self._selectedCoordinates = None

        self._coordinatesLabel = ctk.CTkLabel(
            detailsFrame,
            text="Click on the map to select a location")
        self._coordinatesLabel.pack(anchor=tk.W)


        # Bottom buttons
        frame3 = ctk.CTkFrame(self, fg_color="transparent")
        frame3.pack(fill=tk.X, padx=14, pady=(0, 14))

        cancel = ctk.CTkButton(
            frame3, text="Cancel", command=self.cancel,
            fg_color="gray")
        cancel.pack(side=tk.RIGHT, padx=5)

        self._ok = ctk.CTkButton(
            frame3, text="OK", command=self.ok,
            state=tk.DISABLED)
        self._ok.pack(side=tk.RIGHT, padx=5)

        self._search.set(quote)


    def selectMapPosition(self, coords):

        # Only select coordinates when adding a new location
        if not self._addFrame.winfo_manager():
            return
        
        # Store the selected coordinates
        self._selectedCoordinates = coords

        lat = coords[0]
        lon = coords[1]

        # Fill the coordinate fields
        if self._addFrame.winfo_manager():
            self._lat.set(str(lat))
            self._long.set(str(lon))

        # Remove the previous marker
        self._locationMap.delete_all_marker()

        # Show the selected point
        self._locationMap.set_marker(lat, lon)

        # Display the coordinates
        self._coordinatesLabel.configure(
            text=f"Latitude: {lat:.6f}    Longitude: {lon:.6f}")

    
    def saveLocation(self):
        
        # Get the location name
        name = self._locationName.get().strip()

        if name == "":
            messagebox.showwarning("Missing name", "Enter a location name.")
            return

        # Check the coordinates
        try:
            lat = float(self._lat.get())
            lon = float(self._long.get())
        except ValueError:
            messagebox.showwarning("Invalid coordinates", "Enter valid coordinates.")
            return

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            messagebox.showwarning("Invalid coordinates", "Coordinates are out of range.")
            return

        # Check if the location already exists
        sql = "SELECT id, lat, long FROM locations WHERE name = ? COLLATE NOCASE"
        records = dbAnnot.db.execute(sql, (name,)).fetchall()

        for row in records:
            if row[1] is not None and row[2] is not None:
                if abs(float(row[1]) - lat) < 0.000001 and abs(float(row[2]) - lon) < 0.000001:
                    messagebox.showwarning("Duplicate location", "This location already exists.")
                    return

        if records:
            messagebox.showwarning(
                "Name already exists",
                "A location with this name already exists. Use a more specific name."
            )
            return

        # Insert a new location without changing existing ones
        sql = "INSERT INTO locations (name, lat, long) VALUES (?, ?, ?)"
        dbAnnot.db.execute(sql, (name, lat, lon))
        dbAnnot.conn.commit()

        # Refresh the location list
        self._search.set(name)
        self.updateEntries(name)
        self._addFrame.pack_forget()

        messagebox.showinfo("Saved", "Location saved successfully.")


    def addNew(self):
        # Show the form in the right panel
        self._locationName.set(self._search.get())
        self._lat.set("")
        self._long.set("")

        self._addFrame.pack(
            fill=tk.X,
            pady=(0, 10),
            before=self._locationMap)

        self._ok.configure(state=tk.DISABLED)

    def added(self):
        self.filterList(0,0,0)

    def updateEntries(self, txt):

        self._entries.delete(0, tk.END)

        # Dictionary with name as key and id as value
        self._ids = {}

        # Store coordinates for each search result
        self._positions = {}

        records = None

        if len(txt)<3:
            return

        records = dbAnnot.db.execute("SELECT * from locations where name LIKE '%"+txt+"%' OR alternate LIKE '%"+txt+"%'")

        numRows = 0
        for row in records:
            name = row[2]
            geoId = row[1]

            rowText = name

            # if the locations com from geonames
            if geoId!=None:
                featureClass = row[6]
                featureCode = row[7]
                country = row[8]
                pos = str(row[4])+"/"+str(row[5])

                rowText += " ("+country+")"
                if featureClass=="P":
                    rowText += ", settlement"
                elif featureClass=="A":
                    rowText += ", region"  
                # no SPOTS to avoid businesses               
                elif featureClass!="S":                
                    rowText += ", class:"+featureClass+", code:"+featureCode
                else:
                    continue 
                rowText += " ["+pos+"]"

            else:
                rowText += " (custom location)"
                
            self._ids[rowText] = row[0]
            self._entries.insert(1,rowText)

            # Store coordinates for this location
            if row[4] is not None and row[5] is not None:
                try:
                    lat = float(row[4])
                    lon = float(row[5])
                    self._positions[rowText] = (lat, lon)
                except (ValueError, TypeError):
                    pass

            numRows += 1

    
    def select(self, event):

        # Check that a location is selected
        if not self._entries.curselection():
            return

        index = self._entries.curselection()[0]
        name = self._entries.get(index)

        self._ok.configure(state=tk.NORMAL)

        # Get the coordinates of the selected location
        if name in self._positions:
            lat, lon = self._positions[name]

            # Move the map to the selected location
            self._locationMap.set_position(lat, lon)
            self._locationMap.set_zoom(13)

            # Remove previous markers
            self._locationMap.delete_all_marker()

            # Add a red marker at the selected location
            self._locationMap.set_marker(lat, lon, text=name)

            # Display the coordinates
            self._coordinatesLabel.configure(
                text=f"Latitude: {lat:.6f}    Longitude: {lon:.6f}")

    def cancel(self):
        self.destroy();
 
    def filterList(self, var, index, mode):
        self.updateEntries(self._search.get())
    
    def ok(self): 
        # get person id
        index = self._entries.curselection()[0]
        idLocation = self._ids[self._entries.get(index)]
        self.signalAdd(idLocation)

        # close window
        self.destroy()


