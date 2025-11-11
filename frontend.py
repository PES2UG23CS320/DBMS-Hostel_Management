import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import mysql.connector
from mysql.connector import errorcode
import datetime

# === CONFIG: set your DB connection here ===
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "ashu2006",   # 
    "database": "project_302_320",
    "raise_on_warnings": True,
}

# === DB helper functions ===
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# === Application ===
class HostelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hostel Management (Aligned v2)")
        self.root.geometry("950x620")
        self.current_user_srn = None  # for students: store SRN
        self.build_login()

    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ---------- Login ----------
    def build_login(self):
        self.clear_frame()
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(expand=True, anchor='center')

        ttk.Label(frame, text="Hostel Management", font=("Helvetica", 20)).grid(row=0, column=0, columnspan=2, pady=(0,20))

        # Warden login
        w_frame = ttk.LabelFrame(frame, text="Warden Login (use staff_id and password)", padding=10)
        w_frame.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')
        ttk.Label(w_frame, text="Staff ID").grid(row=0, column=0, sticky='w')
        self.warden_staffid = ttk.Entry(w_frame); self.warden_staffid.grid(row=0, column=1)
        ttk.Label(w_frame, text="Password").grid(row=1, column=0, sticky='w')
        self.warden_pass = ttk.Entry(w_frame, show="*"); self.warden_pass.grid(row=1, column=1)
        ttk.Button(w_frame, text="Login as Warden", command=self.warden_login).grid(row=2, column=0, columnspan=2, pady=10)

        # Student login (SRN + Wifi password)
        s_frame = ttk.LabelFrame(frame, text="Student Login (SRN + Wifi password)", padding=10)
        s_frame.grid(row=1, column=1, padx=10, pady=10, sticky='nsew')
        ttk.Label(s_frame, text="SRN").grid(row=0, column=0, sticky='w')
        self.student_srn = ttk.Entry(s_frame); self.student_srn.grid(row=0, column=1)
        ttk.Label(s_frame, text="Wifi Password").grid(row=1, column=0, sticky='w')
        self.student_pass = ttk.Entry(s_frame, show="*"); self.student_pass.grid(row=1, column=1)
        ttk.Button(s_frame, text="Login as Student", command=self.student_login).grid(row=2, column=0, columnspan=2, pady=10)

    def warden_login(self):
        staffid = self.warden_staffid.get().strip()
        password = self.warden_pass.get().strip()
        if not staffid or not password:
            messagebox.showwarning("Input", "Enter staff id and password.")
            return
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            q = "SELECT COUNT(*) FROM WardenLogin WHERE staff_id=%s AND password=%s"
            cur.execute(q, (staffid, password))
            cnt = cur.fetchone()[0]
            cur.close(); cnx.close()
            if cnt > 0:
                self.build_warden_view(int(staffid))
            else:
                messagebox.showerror("Login failed", "Invalid warden credentials.")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    def student_login(self):
        srn = self.student_srn.get().strip()
        password = self.student_pass.get().strip()
        if not srn or not password:
            messagebox.showwarning("Input", "Enter SRN and Wifi password.")
            return
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            q = "SELECT COUNT(*) FROM Wifi WHERE SRN=%s AND password=%s"
            cur.execute(q, (srn, password))
            cnt = cur.fetchone()[0]
            cur.close(); cnx.close()
            if cnt > 0:
                self.current_user_srn = srn
                self.build_student_view()
            else:
                messagebox.showerror("Login failed", "Invalid student credentials (Wifi password mismatch).")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    # ---------- Warden View ----------
    def build_warden_view(self, staff_id):
        self.clear_frame()
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill='x')
        ttk.Label(top, text=f"Warden Dashboard (staff_id: {staff_id})", font=("Helvetica", 16)).pack(side='left')
        ttk.Button(top, text="Logout", command=self.build_login).pack(side='right')

        main = ttk.Frame(self.root, padding=10)
        main.pack(fill='both', expand=True)

        # Left: actions
        actions = ttk.Frame(main)
        actions.pack(side='left', fill='y', padx=10, pady=10)

        ttk.Button(actions, text="Add New Student", width=28, command=self.ui_add_student).pack(pady=5)
        ttk.Button(actions, text="Update Student Info", width=28, command=self.ui_update_student).pack(pady=5)
        ttk.Button(actions, text="Assign Room to Student", width=28, command=self.ui_assign_room).pack(pady=5)
        ttk.Button(actions, text="Check Fee Status (All Students)", width=28, command=self.warden_view_fee_status).pack(pady=5)
        ttk.Button(actions, text="Check Room Occupancy (All Rooms)", width=28, command=self.warden_view_room_occupancy).pack(pady=5)
        ttk.Button(actions, text="Mark Complaint Resolved", width=28, command=self.ui_mark_complaint_resolved).pack(pady=5)

        # Right: results
        self.warden_result = tk.Text(main, width=90)
        self.warden_result.pack(side='left', fill='both', expand=True, padx=10, pady=10)

    def ui_add_student(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Add New Student")
        labels = ["SRN", "Name", "Contact", "Address", "Admission Date (YYYY-MM-DD)", "Semester (1-8)", "Hostel ID (optional)", "Room ID (optional)", "Wifi username", "Wifi password"]
        entries = {}
        for i, lab in enumerate(labels):
            ttk.Label(dlg, text=lab).grid(row=i, column=0, sticky='w', padx=5, pady=2)
            e = ttk.Entry(dlg)
            e.grid(row=i, column=1, padx=5, pady=2)
            entries[lab] = e

        def do_add():
            try:
                srn = entries["SRN"].get().strip()
                name = entries["Name"].get().strip()
                contact = entries["Contact"].get().strip()
                address = entries["Address"].get().strip() or None
                admission_date = entries["Admission Date (YYYY-MM-DD)"].get().strip()
                sem = entries["Semester (1-8)"].get().strip()
                hostel_id = entries["Hostel ID (optional)"].get().strip() or None
                room_id = entries["Room ID (optional)"].get().strip() or None
                wifi_user = entries["Wifi username"].get().strip()
                wifi_pass = entries["Wifi password"].get().strip()

                # mandatory fields check
                if not (srn and name and contact and admission_date and sem and wifi_user and wifi_pass):
                    messagebox.showwarning("Input", "Please fill mandatory fields (SRN, Name, Contact, Admission Date, Sem, Wifi username/password).")
                    return

                cnx = get_db_connection()
                cur = cnx.cursor()

                # If a room was provided, check capacity first (pre-check avoids DB trigger error in UI)
                if room_id:
                    cur.execute("SELECT capacity FROM Room WHERE room_id = %s", (room_id,))
                    r = cur.fetchone()
                    if not r:
                        messagebox.showerror("Error", "Room not found.")
                        cur.close(); cnx.close(); return
                    capacity = r[0]
                    cur.execute("SELECT COUNT(*) FROM Student WHERE room_id = %s", (room_id,))
                    cnt = cur.fetchone()[0]
                    if cnt >= capacity:
                        messagebox.showerror("Full", "Room is already full (capacity reached).")
                        cur.close(); cnx.close(); return

                # Insert student (parameters ordered correctly)
                cur.execute("""
                    INSERT INTO Student (SRN, name, contact, address, admission_date, sem, hostel_id, room_id)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                """, (srn, name, contact, address, admission_date, int(sem), hostel_id, room_id))

                # Insert Wifi credentials
                cur.execute("INSERT INTO Wifi (SRN, username, password) VALUES (%s,%s,%s)", (srn, wifi_user, wifi_pass))

                cnx.commit()
                cur.close(); cnx.close()
                messagebox.showinfo("Success", "Student added (and Wifi entry created).")
                dlg.destroy()
            except mysql.connector.Error as db_err:
                # DB trigger will produce an error if capacity is exceeded — show its message
                messagebox.showerror("DB error", str(db_err))
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def ui_update_student(self):
        srn = simpledialog.askstring("Update Student", "Enter student SRN to update:", parent=self.root)
        if not srn:
            return
        try:
            cnx = get_db_connection()
            cur = cnx.cursor(dictionary=True)
            cur.execute("SELECT * FROM Student WHERE SRN = %s", (srn,))
            row = cur.fetchone()
            cur.close(); cnx.close()
        except Exception as e:
            messagebox.showerror("DB error", str(e))
            return
        if not row:
            messagebox.showerror("Not found", "Student not found.")
            return

        dlg = tk.Toplevel(self.root)
        dlg.title("Update Student - " + srn)
        labels = [("Name", row.get('name')), ("Contact", row.get('contact')), ("Address", row.get('address')), ("Admission Date (YYYY-MM-DD)", row.get('admission_date')), ("Semester (1-8)", row.get('sem')), ("Hostel ID (nullable)", row.get('hostel_id')), ("Room ID (nullable)", row.get('room_id'))]
        entries = {}
        for i, (lab, val) in enumerate(labels):
            ttk.Label(dlg, text=lab).grid(row=i, column=0, sticky='w')
            e = ttk.Entry(dlg)
            e.grid(row=i, column=1)
            if val is not None:
                e.insert(0, str(val))
            entries[lab] = e

        def do_update():
            try:
                name = entries["Name"].get().strip()
                contact = entries["Contact"].get().strip()
                address = entries["Address"].get().strip() or None
                admission_date = entries["Admission Date (YYYY-MM-DD)"].get().strip()
                sem = int(entries["Semester (1-8)"].get().strip())
                hostel_id = entries["Hostel ID (nullable)"].get().strip() or None
                room_id = entries["Room ID (nullable)"].get().strip() or None

                cnx = get_db_connection()
                cur = cnx.cursor()
                cur.execute("""
                    UPDATE Student
                       SET name=%s, contact=%s, address=%s, admission_date=%s, sem=%s, hostel_id=%s, room_id=%s
                     WHERE SRN=%s
                """, (name, contact, address, admission_date, sem, hostel_id, room_id, srn))
                cnx.commit()
                cur.close(); cnx.close()
                messagebox.showinfo("Success", "Student updated.")
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("DB error", str(e))

        ttk.Button(dlg, text="Update", command=do_update).grid(row=len(labels), column=0, columnspan=2, pady=10)

    def ui_assign_room(self):
        srn = simpledialog.askstring("Assign Room", "Enter student SRN:", parent=self.root)
        if not srn:
            return
        room_id = simpledialog.askstring("Assign Room", "Enter room id to assign:", parent=self.root)
        if not room_id:
            return
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            # Validate room exists
            cur.execute("SELECT capacity FROM Room WHERE room_id = %s", (room_id,))
            r = cur.fetchone()
            if not r:
                messagebox.showerror("Error", "Room not found.")
                cur.close(); cnx.close(); return
            capacity = r[0]
            # Count current assigned students
            cur.execute("SELECT COUNT(*) FROM Student WHERE room_id = %s", (room_id,))
            cnt = cur.fetchone()[0]
            if cnt >= capacity:
                messagebox.showerror("Full", "Room is already full (capacity reached).")
                cur.close(); cnx.close(); return
            # Assign room
            cur.execute("UPDATE Student SET room_id = %s WHERE SRN = %s", (room_id, srn))
            cnx.commit()
            cur.close(); cnx.close()
            messagebox.showinfo("Success", f"Assigned room_id {room_id} to {srn}.")
            # triggers will update Room.status automatically
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    def warden_view_fee_status(self):
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            # Show latest fee status per student (list of Fee entries joined to Student)
            cur.execute("""
                SELECT s.SRN, s.name, f.transaction_id, f.amount, f.status, f.date_of_payment
                FROM Student s LEFT JOIN Fee f ON s.SRN = f.SRN
                ORDER BY s.SRN, f.date_of_payment DESC
            """)
            rows = cur.fetchall()
            cur.close(); cnx.close()
            self.warden_result.delete("1.0", tk.END)
            self.warden_result.insert(tk.END, "SRN\tName\tTxnID\tAmount\tStatus\tDate\n")
            self.warden_result.insert(tk.END, "-"*90 + "\n")
            for r in rows:
                self.warden_result.insert(tk.END, f"{r[0]}\t{r[1] or ''}\t{r[2] or ''}\t{r[3] or ''}\t{r[4] or ''}\t{r[5] or ''}\n")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    def warden_view_room_occupancy(self):
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            # For each room show occupancy using COUNT(Student)
            cur.execute("""
                SELECT r.room_id, r.room_number, r.capacity,
                    (SELECT COUNT(*) FROM Student s WHERE s.room_id = r.room_id) AS current_count,
                    r.status, r.hostel_id
                FROM Room r
                ORDER BY r.room_id
            """)
            rows = cur.fetchall()
            cur.close(); cnx.close()
            self.warden_result.delete("1.0", tk.END)
            self.warden_result.insert(tk.END, "RoomID\tRoomNo\tCapacity\tCurrent\tStatus\tHostelID\n")
            self.warden_result.insert(tk.END, "-"*100 + "\n")
            for r in rows:
                self.warden_result.insert(tk.END, f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}\t{r[5]}\n")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    def ui_mark_complaint_resolved(self):
        comp_id = simpledialog.askinteger("Mark Resolved", "Enter complaint id to mark resolved:", parent=self.root)
        if comp_id is None:
            return
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            cur.execute("UPDATE Complaint SET resolved_status = 'Resolved' WHERE complaint_id = %s", (comp_id,))
            if cur.rowcount == 0:
                messagebox.showerror("Not found", "Complaint id not found.")
            else:
                cnx.commit()
                messagebox.showinfo("Success", "Complaint marked as Resolved.")
            cur.close(); cnx.close()
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    # ---------- Student View ----------
    def build_student_view(self):
        self.clear_frame()
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill='x')
        ttk.Label(top, text=f"Student Dashboard ({self.current_user_srn})", font=("Helvetica", 16)).pack(side='left')
        ttk.Button(top, text="Logout", command=self.logout_student).pack(side='right')

        main = ttk.Frame(self.root, padding=10)
        main.pack(fill='both', expand=True)

        actions = ttk.Frame(main)
        actions.pack(side='left', fill='y', padx=10, pady=10)
        ttk.Button(actions, text="View My Room", width=25, command=self.student_view_room).pack(pady=5)
        ttk.Button(actions, text="View Fee Details", width=25, command=self.student_view_fee).pack(pady=5)
        ttk.Button(actions, text="File a Complaint", width=25, command=self.ui_file_complaint).pack(pady=5)
        ttk.Button(actions, text="Check Complaint Status", width=25, command=self.student_view_complaint_status).pack(pady=5)

        self.student_result = tk.Text(main, width=90)
        self.student_result.pack(side='left', fill='both', expand=True, padx=10, pady=10)

    def logout_student(self):
        self.current_user_srn = None
        self.build_login()

    def student_view_room(self):
        srn = self.current_user_srn
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            # 1) get assigned room_id for the student
            cur.execute("SELECT room_id FROM Student WHERE SRN = %s", (srn,))
            row = cur.fetchone()
            if not row or row[0] is None:
                cur.close(); cnx.close()
                self.student_result.delete("1.0", tk.END)
                self.student_result.insert(tk.END, "You are not assigned a room.\n")
                return

            room_id = row[0]

            # 2) fetch room details
            cur.execute("SELECT room_id, room_number, capacity, status, hostel_id FROM Room WHERE room_id = %s", (room_id,))
            room = cur.fetchone()
            if not room:
                cur.close(); cnx.close()
                self.student_result.delete("1.0", tk.END)
                self.student_result.insert(tk.END, f"Assigned room {room_id} not found in Room table.\n")
                return

            # 3) count students currently assigned to that room
            cur.execute("SELECT COUNT(*) FROM Student WHERE room_id = %s", (room_id,))
            current_count = cur.fetchone()[0]

            cur.close(); cnx.close()

            # 4) display nicely
            self.student_result.delete("1.0", tk.END)
            self.student_result.insert(tk.END,
                f"Room ID: {room[0]}\n"
                f"Room No: {room[1]}\n"
                f"Occupancy: {current_count}/{room[2]}\n"
                f"Status: {room[3]}\n"
                f"Hostel ID: {room[4]}\n"
            )

        except Exception as e:
            messagebox.showerror("DB error", str(e))


    def student_view_fee(self):
        srn = self.current_user_srn
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            cur.execute("SELECT transaction_id, amount, status, date_of_payment FROM Fee WHERE SRN = %s ORDER BY date_of_payment DESC", (srn,))
            rows = cur.fetchall()
            cur.close(); cnx.close()
            self.student_result.delete("1.0", tk.END)
            if not rows:
                self.student_result.insert(tk.END, "No fee records found.\n")
            else:
                self.student_result.insert(tk.END, "TxnID\tAmount\tStatus\tDate\n")
                self.student_result.insert(tk.END, "-"*60 + "\n")
                for r in rows:
                    self.student_result.insert(tk.END, f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

    def ui_file_complaint(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("File Complaint")
        ttk.Label(dlg, text="Category").grid(row=0, column=0, sticky='w')
        e_cat = ttk.Entry(dlg); e_cat.grid(row=0, column=1, padx=5, pady=3)
        ttk.Label(dlg, text="Description (optional notes)").grid(row=1, column=0, sticky='nw')
        t_desc = tk.Text(dlg, width=50, height=8); t_desc.grid(row=1, column=1, padx=5, pady=3)

        def do_file():
            cat = e_cat.get().strip()
            desc = t_desc.get("1.0", tk.END).strip()
            if not cat:
                messagebox.showwarning("Input", "Provide a category for complaint.")
                return
            try:
                cnx = get_db_connection()
                cur = cnx.cursor()
                # complaint_id: we assume user doesn't rely on auto-generation; use a simple max+1 strategy
                cur.execute("SELECT COALESCE(MAX(complaint_id), 400) + 1 FROM Complaint")
                next_id = cur.fetchone()[0]
                lodge_date = datetime.date.today()
                cur.execute("INSERT INTO Complaint (complaint_id, lodge_date, category, resolved_status, SRN) VALUES (%s, %s, %s, %s, %s)",
                            (next_id, lodge_date, cat, 'Pending', self.current_user_srn))
                cnx.commit()
                cur.close(); cnx.close()
                messagebox.showinfo("Success", f"Complaint filed (id: {next_id}).")
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("DB error", str(e))

        ttk.Button(dlg, text="File", command=do_file).grid(row=2, column=0, columnspan=2, pady=10)

    def student_view_complaint_status(self):
        srn = self.current_user_srn
        try:
            cnx = get_db_connection()
            cur = cnx.cursor()
            cur.execute("SELECT complaint_id, lodge_date, category, resolved_status FROM Complaint WHERE SRN = %s ORDER BY lodge_date DESC", (srn,))
            rows = cur.fetchall()
            cur.close(); cnx.close()
            self.student_result.delete("1.0", tk.END)
            if not rows:
                self.student_result.insert(tk.END, "No complaints found.\n")
            else:
                self.student_result.insert(tk.END, "ID\tDate\tCategory\tStatus\n")
                self.student_result.insert(tk.END, "-"*70 + "\n")
                for r in rows:
                    self.student_result.insert(tk.END, f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n")
        except Exception as e:
            messagebox.showerror("DB error", str(e))

# === Run the app ===
def main():
    # Try connecting to DB first
    try:
        cnx = get_db_connection()
        cnx.close()
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            message = "Authentication error: check DB user/password in DB_CONFIG."
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            message = f"Database {DB_CONFIG.get('database')} does not exist."
        else:
            message = str(err)
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("DB Connection Failed", message)
        return


    root = tk.Tk()
    app = HostelApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
