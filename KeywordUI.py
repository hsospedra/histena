#!/usr/bin/python3

import tkinter as tk
import sqlite3 as sq 

from tkinter import ttk

import dbAnnot
from dbAnnot import *

import customtkinter as ctk
from tkinter import messagebox

class KeywordAnnotation(ctk.CTkToplevel):

    # signal to main window that it needs to update citations
    signalAdd = None
    _ids = {}

    def __init__(self, parent, quote):
        super().__init__(parent)
        self.geometry("750x550+300+150")
        self.title("keyword annotation")

        # Main container
        mainFrame = ctk.CTkFrame(self)
        mainFrame.pack(fill=tk.BOTH, expand=True, padx=14, pady=(14, 8))

        # Left panel: search and keyword list
        leftFrame = ctk.CTkFrame(mainFrame, width=320)
        leftFrame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
        leftFrame.pack_propagate(False)

        # Right panel: keyword details
        rightFrame = ctk.CTkFrame(mainFrame)
        rightFrame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        detailsLabel = ctk.CTkLabel(
            rightFrame,
            text="Keyword details",
            font=ctk.CTkFont(size=16, weight="bold"))
        detailsLabel.pack(anchor=tk.W, padx=12, pady=12)

        # Show information about an existing keyword
        self._detailsFrame = ctk.CTkFrame(rightFrame)
        self._detailsFrame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self._detailsName = ctk.CTkLabel(
            self._detailsFrame,
            text="Select a keyword from the list",
            font=ctk.CTkFont(size=14, weight="bold"))
        
        self._detailsName.pack(anchor=tk.W, padx=12, pady=(10, 5))

        self._detailsDescription = ctk.CTkTextbox(
            self._detailsFrame, height=150)
        
        self._detailsDescription.pack(
            fill=tk.BOTH, expand=True, padx=12, pady=5)
        self._detailsDescription.configure(state="disabled")

        # Form for adding a new keyword
        self._addFrame = ctk.CTkFrame(rightFrame)
        self._addFrame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        # Keyword name
        ctk.CTkLabel(
            self._addFrame, text="Keyword"
        ).pack(anchor=tk.W, padx=12, pady=(10, 0))

        self._keyword = tk.StringVar()

        ctk.CTkEntry(
            self._addFrame, textvariable=self._keyword
            ).pack(fill=tk.X, padx=12, pady=5)

        # Keyword description
        ctk.CTkLabel(self._addFrame, text="Description").pack(anchor=tk.W, padx=12, pady=(10, 0))

        self._description = ctk.CTkTextbox(
            self._addFrame, height=150)
        self._description.pack(fill=tk.BOTH, expand=True, padx=12, pady=5)

        # Save button
        self._saveButton = ctk.CTkButton(
            self._addFrame,
            text="Save keyword",
            command=self.saveKeyword)
        self._saveButton.pack(anchor=tk.E, padx=12, pady=12)

        # Hide the form initially
        self._addFrame.pack_forget()

        frame1 = ctk.CTkFrame(leftFrame)
        frame1.pack(fill=tk.X, padx=8, pady=8)
        lbl1 = ctk.CTkLabel(frame1, text="Search")
        lbl1.pack(anchor=tk.W, padx=8, pady=(5, 0))
    
        self._search= tk.StringVar()
        self._search.trace_add("write", self.filterList)
        entry1 = ctk.CTkEntry(frame1, textvariable=self._search)
        entry1.pack(fill=tk.X, padx=8, pady=5)
        addButton = ctk.CTkButton(frame1, text="+ Add new", command=self.addNew)
        addButton.pack(fill=tk.X, padx=8, pady=(5, 8))
 
        frame2 = ctk.CTkFrame(leftFrame)
        frame2.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        lbl2 = ctk.CTkLabel(frame2, text="Entries")
        lbl2.pack(anchor=tk.W, padx=8, pady=5)
        self._entries = tk.Listbox(
            frame2,
            exportselection=False,
            selectmode=tk.SINGLE,
            font=("Arial", 14),
            bg="#F4F6F8",
            fg="#202329",
            selectbackground="#B2D4F7",
            selectforeground="#202329",
            borderwidth=0,
            highlightthickness=0)
        
        self._entries.pack(fill = tk.BOTH, expand=True)
        self._entries.bind('<<ListboxSelect>>',self.select)
       
       # Bottom buttons
        frame3 = ctk.CTkFrame(self, fg_color="transparent")
        frame3.pack(fill=tk.X, padx=14, pady=(0, 14))
        cancelButton = ctk.CTkButton(
            frame3,
            text="Cancel",
            command=self.cancel,
            fg_color="gray")
        
        cancelButton.pack(side=tk.RIGHT, padx=5)

        # change for okButton
        self._ok = ctk.CTkButton(
            frame3,
            text="OK",
            command=self.ok,
            state=tk.DISABLED)
        
        self._ok.pack(side=tk.RIGHT, padx=5)

        self._search.set("")

    def addNew(self):

        # Hide existing keyword details
        self._detailsFrame.pack_forget()

        # Show the form in the right panel
        self._keyword.set(self._search.get())
        self._description.delete("1.0", tk.END)

        self._addFrame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
        self._ok.configure(state=tk.DISABLED)


    def saveKeyword(self):

        # Read the keyword name and description
        name = self._keyword.get().strip()
        description = self._description.get("1.0", tk.END).strip()

        # Check that the name is not empty
        if name == "":
            messagebox.showwarning("Missing keyword", "Enter a keyword name.")
            return

        # Check if the keyword already exists
        sql = "SELECT id FROM keywords WHERE name = ? COLLATE NOCASE"
        existing = dbAnnot.db.execute(sql, (name,)).fetchone()

        if existing:
            messagebox.showwarning(
                "Duplicate keyword",
                "This keyword already exists.")
            return

        # Save the new keyword
        sql = "INSERT INTO keywords (name, description) VALUES (?, ?)"
        dbAnnot.db.execute(sql, (name, description))
        dbAnnot.conn.commit()

        # Refresh the list
        self._search.set(name)
        self.updateEntries(name)

        # Select the newly created keyword
        for index in range(self._entries.size()):
            if self._entries.get(index) == name:
                self._entries.selection_set(index)
                self._entries.see(index)
                break

        self._ok.configure(state=tk.NORMAL)
        self._addFrame.pack_forget()
        self._detailsFrame.pack(
            fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
        self.select(None)


    def added(self):
        self._search.set("")

    # XRC TODO fer-ho com amb places basat en select, és molt més ràpid

    def updateEntries(self, txt):
        records = dbAnnot.db.execute("SELECT * from keywords")

        self._entries.delete(0, tk.END)
        # dictionary with name as key and id as value
        self._ids = {}
        listValues = []

        for row in records:
            keyword = row[1]
            # filter if search is being used
            if txt!="" and keyword.lower().find(txt.lower())==-1:
                continue
                
            self._ids[keyword] = row[0]
            listValues.append(keyword)

        listValues = sorted(listValues, key=str.casefold)
        index = 0

        for value in listValues:
            self._entries.insert(index, value)
            index += 1

    def select(self, event):
        if not self._entries.curselection():
            return

        index = self._entries.curselection()[0]
        name = self._entries.get(index)

        self._ok.configure(state=tk.NORMAL)

        # Get the selected keyword description
        keywordId = self._ids[name]
        sql = "SELECT description FROM keywords WHERE id = ?"
        row = dbAnnot.db.execute(sql, (keywordId,)).fetchone()

        description = ""
        if row and row[0]:
            description = row[0]

        # Show the keyword details
        self._detailsName.configure(text=name)

        self._detailsDescription.configure(state="normal")
        self._detailsDescription.delete("1.0", tk.END)
        self._detailsDescription.insert("1.0", description)
        self._detailsDescription.configure(state="disabled")

    def cancel(self):
        self.destroy();

    def filterList(self, var, index, mode):
        self.updateEntries(self._search.get())
    
    def ok(self): 
        # get keyword id
        index = self._entries.curselection()[0]
        idKeyword = self._ids[self._entries.get(index)]
        self.signalAdd(idKeyword)

        # close window
        self.destroy()

class KeywordInsertion(tk.Toplevel):   

    # signal/callback to update keyword entries
    signalAdded = None
    
    def __init__(self, parent, initialText):
        super().__init__(parent)
        self.geometry("400x300+800+300")
        self.title("add new keyword")

        frame1 = tk.Frame(self)
        frame1.pack(fill=tk.X)

        lbl1 = tk.Label(frame1, text="Keyword", width=10)
        lbl1.pack(side=tk.LEFT, padx=5, pady=5)
        
        self._keyword = tk.StringVar()
        self._keyword.set(initialText)
        self._keyword.trace_add("write", self.enableEntry)
        
        entry1 = tk.Entry(frame1, textvariable=self._keyword)
        entry1.pack(fill=tk.X, padx=5, expand=True)

        frame2 = tk.Frame(self)
        frame2.pack(fill=tk.BOTH, expand=True)

        lbl2 = tk.Label(frame2, text="Description", width=10)
        lbl2.pack(side=tk.LEFT, anchor=tk.N, padx=5, pady=5)

        self._description = tk.Text(frame2, width=20, height=10)
        self._description.pack(fill=tk.BOTH, pady=5, padx=5, expand=True)

        frame3 = tk.Frame(self, padx=5, pady=5, borderwidth=1)
        frame3.pack(fill=tk.X, expand=True)
        cancelButton = tk.Button(frame3, text ="cancel",command=self.cancel)
        cancelButton.pack(side=tk.RIGHT)
        self._okButton = tk.Button(frame3, text ="ok",command=self.ok)
        self._okButton.pack(side=tk.RIGHT)
        self._okButton.config(state=tk.DISABLED)

        # check state of ok button
        self.enableEntry(0,0,0)

    def cancel(self):
        self.destroy();

    def ok(self):
        sql = 'INSERT INTO keywords (name, description) VALUES (?,?)'
        values = (self._keyword.get(), self._description.get(1.0,tk.END))
        dbAnnot.db.execute(sql, values)
        dbAnnot.conn.commit()

        self.signalAdded()
        self.destroy()

    def enableEntry(self, var, index, mode):
        if self._keyword.get()=="":
            self._okButton.config(state=tk.DISABLED)
        else:
            self._okButton.config(state=tk.NORMAL)


