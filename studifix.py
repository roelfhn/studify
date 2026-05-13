import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from tkcalendar import Calendar  # Using tkcalendar for date selection
from PIL import Image, ImageTk  # Ensure you have Pillow installed
import webbrowser  # To open Google Docs
import sqlite3

class StudifyApp(tk.Tk):  # Pastikan StudifyApp diwarisi dari tk.Tk
        def __init__(self):
            super().__init__()  # Inisialisasi tkinter root
            self.title("Studify App")
            self.geometry("800x600")
            self.configure(bg="#d9e6f2")
            self.tasks = []  # For tracking progress
            self.milestones = []  # For timeline management
            self.team_members = []  # For team management
            self.notes = []  # To store notes
            
            self.create_gui()

        def create_gui(self):
            
            # --------------------------------------
            # 1. HEADER (Title and Profile)
            # --------------------------------------
            header_frame = tk.Frame(bg="#d9e6f2", height=50)
            header_frame.pack(fill=tk.X)

            tk.Label(header_frame, text="STUDIFY", font=("Arial", 16, "bold"), bg="#d9e6f2").pack(side=tk.LEFT, padx=10)
            tk.Label(header_frame, text="Laporan Proyek", font=("Arial", 16), bg="#d9e6f2").pack(side=tk.LEFT, padx=20)
            
            # Added search entry widget and saved it to self.search_entry
            self.search_entry = tk.Entry(header_frame, width=30, font=("Arial", 12))
            self.search_entry.pack(side=tk.LEFT, padx=10)
            tk.Button(header_frame, text="🔍", font=("Arial", 12), command=self.search_action).pack(side=tk.LEFT)

            tk.Button(header_frame, text="👤", bg="#d9e6f2", relief=tk.FLAT, font=("Arial", 14),
                    command=self.profile_action).pack(side=tk.RIGHT, padx=10)
            

            # --------------------------------------
            # 2. SIDEBAR (Navigation Menu)
            # --------------------------------------
            sidebar = tk.Frame(bg="#f0f0f0", width=200)
            sidebar.pack(side=tk.LEFT, fill=tk.Y)

            buttons = [
                ("Pelacakan Progres", self.show_progress),
                ("Manajemen Timeline", self.show_timeline),
                ("Manajemen Tim", self.show_team_management),
                ("Laporan Proyek", self.generate_report)
            ]

            for text, command in buttons:
                btn = tk.Button(sidebar, text=text, width=20, font=("Arial", 12), command=command)
                btn.pack(pady=5)

            # --------------------------------------
            # 3. CONTENT AREA (Where content is displayed)
            # --------------------------------------
            self.content_area = tk.Frame(bg="#d9e6f2")
            self.content_area.pack(fill=tk.BOTH, expand=True)
            self.show_progress()

        def clear_content_area(self):
            for widget in self.content_area.winfo_children():
                widget.destroy()

        # --------------------------------------
        # 4. Fitur Pelacakan Progres (Tracking Progress)
        # --------------------------------------
        def show_progress(self):
            self.clear_content_area()
            tk.Label(self.content_area, text="Pelacakan Progres Proyek", font=("Arial", 14), bg="#d9e6f2").pack(pady=10)

            # Add Task Section
            task_frame = tk.Frame(self.content_area, bg="#d9e6f2")
            task_frame.pack(pady=10)

            tk.Label(task_frame, text="Nama Tugas:", font=("Arial", 12), bg="#d9e6f2").grid(row=0, column=0, padx=5, pady=5)
            task_name_var = tk.StringVar()
            tk.Entry(task_frame, textvariable=task_name_var, width=25).grid(row=0, column=1, padx=5, pady=5)

            tk.Label(task_frame, text="Status:", font=("Arial", 12), bg="#d9e6f2").grid(row=1, column=0, padx=5, pady=5)
            status_var = tk.StringVar(value="Belum Mulai")
            ttk.Combobox(task_frame, textvariable=status_var, values=["Belum Mulai", "Sedang Berjalan", "Selesai"],
                        state="readonly", width=22).grid(row=1, column=1, padx=5, pady=5)

            tk.Label(task_frame, text="Progres (%):", font=("Arial", 12), bg="#d9e6f2").grid(row=2, column=0, padx=5, pady=5)
            progress_var = tk.IntVar()
            tk.Entry(task_frame, textvariable=progress_var, width=25).grid(row=2, column=1, padx=5, pady=5)

            tk.Label(task_frame, text="Catatan:", font=("Arial", 12), bg="#d9e6f2").grid(row=3, column=0, padx=5, pady=5)
            note_var = tk.StringVar()
            tk.Entry(task_frame, textvariable=note_var, width=25).grid(row=3, column=1, padx=5, pady=5)

            def add_task():
                task_name = task_name_var.get()
                status = status_var.get()
                progress = progress_var.get()
                note = note_var.get()

                if task_name and (0 <= progress <= 100):
                    task = {"name": task_name, "status": status, "progress": progress, "note": note}
                    self.tasks.append(task)
                    self.notes.append(note)  # Save notes
                    
                     # Save to database
                    conn = sqlite3.connect("studify.db")
                    cursor = conn.cursor()
                    try:
                        cursor.execute("INSERT INTO tasks (task_name, status, progress, notes) VALUES (?, ?, ?, ?)",
                                    (task_name, status, progress, note))
                        conn.commit()
                        messagebox.showinfo("Success", "Task added successfully!")
                    except sqlite3.IntegrityError:
                        messagebox.showerror("Error", "Task already exists or constraint violation")
                    finally:
                        conn.close()

                    self.show_progress()
                else:
                    messagebox.showerror("Error", "Pastikan semua data valid dan progres antara 0-100.")

            tk.Button(task_frame, text="Tambah Tugas", command=add_task).grid(row=4, column=0, columnspan=2, pady=10)

            def load_tasks(self):
                self.tasks.clear()  # Clear the current tasks list
                conn = sqlite3.connect("studify.db")
                cursor = conn.cursor()
                try:
                    cursor.execute("SELECT task_name, status, progress, notes FROM tasks")
                    rows = cursor.fetchall()
                    for row in rows:
                        task = {
                            "name": row[0],
                            "status": row[1],
                            "progress": row[2],
                            "note": row[3]
                        }
                        self.tasks.append(task)  # Append to the tasks list
                except sqlite3.Error as e:
                    messagebox.showerror("Error", f"Failed to load tasks: {e}")
                finally:
                    conn.close()

            # Display Tasks Section
            columns = ("Nama Tugas", "Status", "Progres (%)", "Catatan")
            tree = ttk.Treeview(self.content_area, columns=columns, show="headings", height=10)
            tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=200)

            for task in self.tasks:
                tree.insert("", tk.END, values=(task["name"], task["status"], task["progress"], task["note"]))

        # --------------------------------------
        # 5. Fitur Manajemen Timeline (Timeline Management)
        # --------------------------------------
        def show_timeline(self, search_query=None):
            self.clear_content_area()
            tk.Label(self.content_area, text="Manajemen Timeline", font=("Arial", 14), bg="#d9e6f2").pack(pady=10)

            # Timeline Cards
            timeline_frame = tk.Frame(self.content_area, bg="#d9e6f2")
            timeline_frame.pack(pady=10, fill=tk.BOTH, expand=True)

            milestones_to_show = self.milestones
            if search_query:
                milestones_to_show = [milestone for milestone in self.milestones if search_query.lower() in milestone['name'].lower()]

            for milestone in milestones_to_show:
                self.create_milestone_card(timeline_frame, milestone)

            # Add Button
            tk.Button(self.content_area, text="+", font=("Arial", 16), bg="#cfe2f3", command=self.add_milestone,
                    relief=tk.FLAT).pack(side=tk.BOTTOM, pady=10)

        def create_milestone_card(self, parent, milestone):
            card = tk.Frame(parent, bg="#cfe2f3", bd=2, relief=tk.RAISED, width=200, height=100)
            card.pack(side=tk.LEFT, padx=10, pady=10)

            tk.Label(card, text=milestone['name'], font=("Arial", 12, "bold"), bg="#cfe2f3").pack(pady=5)
            tk.Label(card, text=f"Mulai: {milestone['start']}", font=("Arial", 10), bg="#cfe2f3").pack()
            tk.Label(card, text=f"Selesai: {milestone['end']}", font=("Arial", 10), bg="#cfe2f3").pack()
            tk.Label(card, text=f"Progres: {milestone['progress']}%", font=("Arial", 10), bg="#cfe2f3").pack()

            if milestone.get('image'):  # Check if there is an image
                img_label = tk.Label(card, bg="#cfe2f3")
                img_label.pack(pady=5)
                image = Image.open(milestone['image'])  # Open the image
                image = image.resize((50, 50))  # Resize the image to fit the card
                img = ImageTk.PhotoImage(image)  # Convert to PhotoImage
                img_label.config(image=img)
                img_label.image = img  # Keep a reference to the image to prevent garbage collection

        def add_milestone(self):
            name = simpledialog.askstring("Tambah Milestone", "Masukkan nama milestone:")
            if not name:
                return
            
            # Menambahkan Kalender untuk memilih tanggal
            start_date = self.select_date("Mulai")
            end_date = self.select_date("Selesai")
            progress = simpledialog.askinteger("Tambah Milestone", "Masukkan progres (0-100):")

            # Ask for image
            image_path = filedialog.askopenfilename(title="Pilih Gambar", filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif")])

            if name and start_date and end_date and progress is not None:
                milestone = {
                    "name": name,
                    "start": start_date,
                    "end": end_date,
                    "progress": progress
                }
                if image_path:  # If there is an image selected, save its path
                    milestone["image"] = image_path
                    
                    # Simpan ke database
            try:
                conn = sqlite3.connect("studify.db")
                cursor = conn.cursor()
                cursor.execute("INSERT INTO milestones (name, start_date, end_date, progress, image) VALUES (?, ?, ?, ?, ?)",
                            (name, start_date, end_date, progress, image_path))
                conn.commit()
                messagebox.showinfo("Success", "Milestone added successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Milestone already exists or constraint violation")
            finally:
                conn.close()

                self.milestones.append(milestone)
                self.show_timeline()

        def select_date(self, label):
            def on_date_select():
                selected_date = cal.get_date()
                top.destroy()
                return selected_date

            top = tk.Toplevel()
            top.title(f"Pilih Tanggal {label}")
            cal = Calendar(top, selectmode='day', date_pattern='yyyy-mm-dd')
            cal.pack(padx=10, pady=10)
            tk.Button(top, text="Pilih", command=on_date_select).pack(pady=10)
            top.wait_window(top)
            return cal.get_date()

        

        # --------------------------------------
        # 6. Fitur Manajemen Tim (Team Management)
        # --------------------------------------
        def show_team_management(self):
            self.clear_content_area()
            tk.Label(self.content_area, text="Manajemen Anggota Tim", font=("Arial", 14), bg="#d9e6f2").pack(pady=10)

            # Tabel anggota tim
            table_frame = tk.Frame(self.content_area, bg="#d9e6f2")
            table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            self.tree = ttk.Treeview(table_frame, columns=("Nama", "Peran", "Kontak"), show="headings", height=10)
            self.tree.heading("Nama", text="Nama")
            self.tree.heading("Peran", text="Peran")
            self.tree.heading("Kontak", text="Kontak")
            self.tree.column("Nama", anchor="center", width=150)
            self.tree.column("Peran", anchor="center", width=100)
            self.tree.column("Kontak", anchor="center", width=150)
            self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

            # Scrollbar
            scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
            self.tree.configure(yscroll=scrollbar.set)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            # Tombol aksi
            action_frame = tk.Frame(self.content_area, bg="#d9e6f2")
            action_frame.pack(fill=tk.X, pady=10)

            tk.Button(action_frame, text="Tambah Anggota", bg="#cfe2f3", command=self.add_team_member).pack(side=tk.LEFT, padx=5)
            tk.Button(action_frame, text="Edit Anggota", bg="#cfe2f3", command=self.edit_team_member).pack(side=tk.LEFT, padx=5)
            tk.Button(action_frame, text="Hapus Anggota", bg="#cfe2f3", command=self.delete_team_member).pack(side=tk.LEFT, padx=5)
           
            # Load data dari database
            self.load_team_members()
        def load_team_members(self):
            try:
                conn = sqlite3.connect("studify.db")
                cursor = conn.cursor()
                
                # Pastikan query SELECT benar
                cursor.execute("SELECT name, role, contact FROM team_members")
                
                # Fetch semua data
                members = cursor.fetchall()
                
                # Bersihkan treeview sebelumnya
                for i in self.tree.get_children():
                    self.tree.delete(i)
                
                # Masukkan data ke treeview
                for member in members:
                    self.tree.insert("", "end", values=member)
                
                conn.close()
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", f"Terjadi kesalahan: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"Terjadi kesalahan: {e}")

        def add_team_member(self):
            name = simpledialog.askstring("Tambah Anggota", "Masukkan nama:")
            if not name:
                return
            
            role = simpledialog.askstring("Tambah Anggota", "Masukkan peran:")
            if not role:
                return

            # Validasi input nomor telepon
            while True:
                contact = simpledialog.askstring("Tambah Anggota", "Masukkan nomor telepon:")
                if contact is None:  # Jika pengguna membatalkan input
                    return
                if contact.isdigit():  # Validasi apakah hanya angka
                    break
                else:
                    messagebox.showerror("Error", "Nomor telepon hanya boleh berisi angka.")

            # Simpan data anggota tim ke database
            conn = sqlite3.connect("studify.db")
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO team_members (name, role, contact) VALUES (?, ?, ?)",
                            (name, role, contact))
                conn.commit()
                messagebox.showinfo("Success", "Team member added successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Team member already exists or constraint violation")
            finally:
                conn.close()

            # Simpan data anggota tim
            self.team_members.append({"name": name, "role": role, "contact": contact})
            self.tree.insert("", "end", values=(name, role, contact))

        def edit_team_member(self):
            selected_item = self.tree.selection()
            if not selected_item:
                messagebox.showwarning("Peringatan", "Pilih anggota tim untuk diedit.")
                return

            selected_member = self.tree.item(selected_item[0], 'values')

            if len(selected_member) < 3:
                    messagebox.showerror("Error", "Data anggota tim tidak lengkap.")
                    return


            new_name = simpledialog.askstring("Edit Anggota", "Edit nama:", initialvalue=selected_member[0])
            new_role = simpledialog.askstring("Edit Anggota", "Edit peran:", initialvalue=selected_member[1])

            # Validasi input nomor telepon untuk edit
            while True:
                new_contact = simpledialog.askstring("Edit Anggota", "Edit nomor telepon:", initialvalue=selected_member[2])
                if new_contact is None:
                    return
                if new_contact.isdigit():
                    break
                else:
                    messagebox.showerror("Error", "Nomor telepon hanya boleh berisi angka.")

            if new_name and new_role and new_contact:
                # Update data di database
                conn = sqlite3.connect("studify.db")
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        UPDATE team_members 
                        SET name=?, role=?, contact=? 
                        WHERE name=? AND role=? AND contact=?
                """, (new_name, new_role, new_contact, 
                    selected_member[0], selected_member[1], selected_member[2]))
                
                    conn.commit()
                    messagebox.showinfo("Success", "Team member updated successfully!")
                    
                    self.tree.item(selected_item[0], values=(new_name, new_role, new_contact))
                    self.load_team_members()  # Refresh data dari database    
                except sqlite3.Error as e:
                    messagebox.showerror("Error", f"Failed to update team member: {e}")
                finally:
                    conn.close()

                    
        def delete_team_member(self):
            selected_item = self.tree.selection()
            if not selected_item:
                messagebox.showwarning("Peringatan", "Pilih anggota tim untuk dihapus.")
                return
            selected_member = self.tree.item(selected_item[0], 'values')

            confirm = messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus anggota ini?")
            if confirm:
               
                 # Hapus dari database
                conn = sqlite3.connect("studify.db")
                cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM team_members WHERE name=? AND role=? AND contact=?",
                               (selected_member[0], selected_member[1], selected_member[2]))
                conn.commit()
                messagebox.showinfo("Success", "Team member deleted successfully!")
               
                self.tree.delete(selected_item[0])
                
                self.load_team_members()
            
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to delete team member: {e}")
            finally:
                conn.close()

               
                

        # --------------------------------------
        # 7. Fitur Laporan Proyek (Project Report)
        # --------------------------------------
        def generate_report(self):
            self.clear_content_area()
            tk.Label(self.content_area, text="Laporan Proyek", font=("Arial", 14), bg="#d9e6f2").pack(pady=10)

            # Add a table
            columns = ("Tugas", "Status", "Capaian")
            tree = ttk.Treeview(self.content_area, columns=columns, show="headings", height=10)
            tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)

            # Populate the table with data from tasks and team members
            for task in self.tasks:
                # Find team members associated with the task (based on roles)
                team_names = ", ".join([member["name"] for member in member["role"] in task["name"]])
                tree.insert("", tk.END, values=(task["name"], task["status"], f"{task['progress']}%"))

            # Add a button for Google Docs link
            tk.Button(self.content_area, text="Buka Google Docs", font=("Arial", 12), bg="#cfe2f3", 
                    command=self.open_google_docs, relief=tk.FLAT).pack(pady=10)

        def open_google_docs(self):
            url = "https://docs.google.com/document/d/1V7646lmYhbYE-pmsx6Cv0W2GtP3rVnPV0wFkrcFNTKk/edit?usp=sharing"
            webbrowser.open(url)
        # --------------------------------------
        # 8. Fitur Profil (Profile Management)
        # --------------------------------------
        def profile_action(self):
            # Membuat jendela baru untuk profil
            profile_window = tk.Toplevel(self)
            profile_window.title("Profil Anda")
            profile_window.geometry("300x400")
            profile_window.configure(bg="#d9e6f2")

            # Sapaan dengan nama pengguna
            greeting_label = tk.Label(profile_window, text=f"Hi, {self.username}!", font=("Arial", 14), bg="#d9e6f2")
            greeting_label.pack(pady=10)

            # Container untuk form
            form_frame = tk.Frame(profile_window, bg="#d9e6f2")
            form_frame.pack(pady=10, padx=10, fill="x")

            # Data user
            user_info = {
                "Nama": "barre apparel",
                "Email": "barreapparel@shop.com",
                "Nomor Telepon": "0895335183541"
            }

            # Simpan entries untuk pengolahan data
            self.entry_fields = {}  # Dictionary untuk menyimpan entry field

            # Membuat form
            for idx, (key, value) in enumerate(user_info.items()):
                tk.Label(form_frame, text=f"{key}:", bg="#d9e6f2", font=("Arial", 12)).grid(row=idx, column=0, sticky=tk.W, padx=10, pady=5)
                entry = tk.Entry(form_frame, width=30)
                entry.insert(0, value)
                entry.grid(row=idx, column=1, padx=10, pady=5)
                self.entry_fields[key] = entry  # Simpan entry field ke dictionary

            # Tombol Simpan Perubahan
            save_button = tk.Button(profile_window, text="Simpan Perubahan", bg="#4CAF50", fg="white", font=("Arial", 12),
                                    command=lambda: self.save_profile(profile_window))
            save_button.pack(pady=10)

            # Tombol Logout
            logout_button = tk.Button(profile_window, text="Logout", bg="#ff6666", fg="white", font=("Arial", 12),
                                    command=self.logout)
            logout_button.pack(pady=10)

        def save_profile(self, window):
            """Fungsi untuk menyimpan profil yang diperbarui."""
            print("Profil disimpan:")
            for key, entry in self.entry_fields.items():
                value = entry.get()
                print(f"{key}: {value}")  # Cetak perubahan (bisa diganti dengan logika penyimpanan ke database)

            messagebox.showinfo("Profil", "Perubahan berhasil disimpan.")
            window.destroy()  # Tutup jendela profil

        def logout(self):
            """Fungsi logout untuk kembali ke halaman login."""
            self.destroy()  # Tutup aplikasi utama
            login_app = LoginPage()  # Kembali ke halaman login
            login_app.mainloop()


        # --------------------------------------
        # 9. Fitur Pencarian (Search)
        # --------------------------------------
        
        def search_action(self):
            query = self.search_entry.get()
            self.show_timeline(query) 


 # Tambahkan ke database
            conn = sqlite3.connect("studify.db")
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM tasks WHERE task_name=? , status=? , progres_percent=? , notes=? , updated_at=?", (task_name, status, progres_percent, notes, updated_at))
                conn.commit()
                messagebox.showinfo("Success", "Sign Up successful!")
                self.back_to_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists")
            finally:
                conn.close()


class LoginPage(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Login Page")
            self.geometry("400x500")
            self.configure(bg="#B3D9FF")  # Warna biru pastel

            # Membuat frame utama
            self.main_frame = tk.Frame(self, bg="#B3D9FF")
            self.main_frame.pack(expand=True, fill="both", padx=20, pady=20)

            self.create_widgets()

        def create_widgets(self):
            # Header
            self.header_label = tk.Label(self.main_frame, text="Welcome to Studify!", font=("Arial", 24, "bold"), bg="#B3D9FF", fg="#003366")
            self.header_label.pack(pady=10)

            # Entry username
            self.username_label = tk.Label(self.main_frame, text="Username", font=("Arial", 12), bg="#B3D9FF", fg="#003366")
            self.username_label.pack(anchor="w", padx=10, pady=5)
            self.username_entry = tk.Entry(self.main_frame, font=("Arial", 12), bd=2, relief="solid")
            self.username_entry.pack(pady=5, fill="x", padx=20)

            # Entry password
            self.password_label = tk.Label(self.main_frame, text="Password", font=("Arial", 12), bg="#B3D9FF", fg="#003366")
            self.password_label.pack(anchor="w", padx=10, pady=5)
            self.password_entry = tk.Entry(self.main_frame, font=("Arial", 12), show="*", bd=2, relief="solid")
            self.password_entry.pack(pady=5, fill="x", padx=20)

            # Tombol Login
            self.login_button = tk.Button(self.main_frame, text="Login", font=("Arial", 14, "bold"), bg="#00509E", fg="white", activebackground="#003366", command=self.login)
            self.login_button.pack(pady=20, padx=20, fill="x")

            # Link ke halaman sign-up
            self.signup_label = tk.Label(self.main_frame, text="Don't have an account? Sign Up", font=("Arial", 10), fg="#003366", bg="#B3D9FF", cursor="hand2")
            self.signup_label.pack(pady=10)
            self.signup_label.bind("<Button-1>", lambda e: self.open_signup_page())

        def login(self):
            username = self.username_entry.get()
            password = self.password_entry.get()

            # Periksa database
            conn = sqlite3.connect("studify.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user = cursor.fetchone()
            conn.close()

            if user:
                messagebox.showinfo("Success", "Login successful!")
                self.destroy()  # Tutup jendela login
                studify_app = StudifyApp()  # Buat instance StudifyApp
                studify_app.mainloop()  # Jalankan StudifyApp
            else:
                messagebox.showerror("Error", "Invalid username or password")

        def open_signup_page(self):
            self.withdraw()  # Sembunyikan halaman login
            SignUpPage(self)


class SignUpPage(tk.Toplevel):
        def __init__(self, parent):
            super().__init__(parent)
            self.title("Sign Up Page")
            self.geometry("400x600")
            self.configure(bg="#B3D9FF")  # Warna biru pastel

            # Membuat frame utama
            self.main_frame = tk.Frame(self, bg="#B3D9FF")
            self.main_frame.pack(expand=True, fill="both", padx=20, pady=20)

            self.create_widgets()

        def create_widgets(self):
            # Header
            self.header_label = tk.Label(self.main_frame, text="Sign Up", font=("Arial", 24, "bold"), bg="#B3D9FF", fg="#003366")
            self.header_label.pack(pady=10)

            # Entry username
            self.username_label = tk.Label(self.main_frame, text="Username", font=("Arial", 12), bg="#B3D9FF", fg="#003366")
            self.username_label.pack(anchor="w", padx=10, pady=5)
            self.username_entry = tk.Entry(self.main_frame, font=("Arial", 12), bd=2, relief="solid")
            self.username_entry.pack(pady=5, fill="x", padx=20)

            # Entry password
            self.password_label = tk.Label(self.main_frame, text="Password", font=("Arial", 12), bg="#B3D9FF", fg="#003366")
            self.password_label.pack(anchor="w", padx=10, pady=5)
            self.password_entry = tk.Entry(self.main_frame, font=("Arial", 12), show="*", bd=2, relief="solid")
            self.password_entry.pack(pady=5, fill="x", padx=20)

            # Entry confirm password
            self.confirm_password_label = tk.Label(self.main_frame, text="Confirm Password", font=("Arial", 12), bg="#B3D9FF", fg="#003366")
            self.confirm_password_label.pack(anchor="w", padx=10, pady=5)
            self.confirm_password_entry = tk.Entry(self.main_frame, font=("Arial", 12), show="*", bd=2, relief="solid")
            self.confirm_password_entry.pack(pady=5, fill="x", padx=20)

            # Tombol sign-up
            self.signup_button = tk.Button(self.main_frame, text="Sign Up", font=("Arial", 14, "bold"), bg="#00509E", fg="white", activebackground="#003366", command=self.signup)
            self.signup_button.pack(pady=20, padx=20, fill="x")

            # Link kembali ke login
            self.login_label = tk.Label(self.main_frame, text="Already have an account? Login", font=("Arial", 10), fg="#003366", bg="#B3D9FF", cursor="hand2")
            self.login_label.pack(pady=10)
            self.login_label.bind("<Button-1>", lambda e: self.back_to_login())

        def signup(self):
            username = self.username_entry.get()
            password = self.password_entry.get()
            confirm_password = self.confirm_password_entry.get()

            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match!")
                return

            # Tambahkan ke database
            conn = sqlite3.connect("studify.db")
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
                conn.commit()
                messagebox.showinfo("Success", "Sign Up successful!")
                self.back_to_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists")
            finally:
                conn.close()

        def back_to_login(self):
            self.destroy()  # Tutup halaman signup
            self.master.deiconify()  # Tampilkan kembali halaman login


if __name__ == "__main__":
    # Membuat koneksi dan tabel jika belum ada
    
    conn = sqlite3.connect("studify.db")
    cursor = conn.cursor()

    # Commit perubahan dan tutup koneksi
    conn.commit()
    conn.close()
    print("Database berhasil dibuat dan tabel telah terhubung.")



    login_app = LoginPage()
    login_app.mainloop()