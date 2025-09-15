import os
from datetime import datetime 
from datetime import timedelta
from utils import generate_id
from request import Request
from database import DatabaseManager
from thesis import Thesis
from tkinter import filedialog
import tkinter as tk
import mimetypes

class CLI:
    def __init__(self, db):
        self.db = db
        self.current_user = None

    def run(self):
        """Run the main CLI loop."""
        while True:
            print("\n1. Student Login\n2. Professor Login\n3. Exit")
            choice = input("Select: ")
            if choice == "1":
                self.student_login()
            elif choice == "2":
                self.professor_login()
            elif choice == "3":
                break
 
    def student_login(self):
        """Handle student login."""
        stu_id = input("Student ID: ")
        stu_password = input("Password: ")
        students = self.db.load_stu()
        result = self.db.search_stu_by_id(stu_id)
        if result is not None:
            if result["password"]== stu_password:
                self.current_user = result
                self.student_menu()
                return
        print("Login failed!")

    def student_menu(self):
        """Display student menu."""
        while True:
            print("\n1. Thesis Request\n2. View Request Status\n3. Submit Defense Request\n4. view_defense_request_status\n5. Search Thesis\n6. Change Password\n7. Exit")
            choice = input("Select: ")
            if choice == "1":
                self.request_thesis()
            elif choice == "2":
                self.view_thesis_request_status()
            elif choice == "3":
                self.request_defense()
            elif choice == "4":
                self.view_defense_request_status()
            elif choice == "5":
                self.search_theses()
            elif choice == "6":
                self.change_password_stu()
            elif choice == "7":
                break
  
    def professor_login(self):
        """Handle professor login."""
        prof_id = input("Professor ID: ")
        prof_password = input("Password: ")
        professors = self.db.load_prof()
        result = self.db.search_prof_by_prof_id(prof_id)
        if result is not None:
            if result["password"]== prof_password:
                self.current_user = result
                self.professor_menu()
                return
        print("Login failed!")

    def professor_menu(self):
        """Display professor menu."""
        while True:
            print("\n1. View and Approve Thesis Requests\n2. Manage Defense Requests\n3. Enter Grade\n4. Search Thesis\n5. Change Password\n6. Exit")
            choice = input("Select: ")
            if choice == "1":
                self.view_approve_requests()
            elif choice == "2":
                self.manage_defense_requests()
            elif choice == "3":
                self.submit_score()
            elif choice == "4":
                self.search_theses()
            elif choice == "5":
                self.change_password_prof()
            elif choice == "6":
                break        

    def show_courses(self):
        '''show courses that students can request for'''
        courses = self.db.load_prof() 
        # Define headers
        headers = ["Course ID", "Title", "Professor ID", "Capacity"]
        
        # Calculate max width for each column
        col_widths = [max(len(str(header)), max((len(str(course[field])) for course in courses), default=0)) 
                    for header, field in zip(headers, ["course_id", "title", "prof_id", "capacity"])]
        
        # Print header
        print("+" + "+".join("-" * (width + 2) for width in col_widths) + "+")
        print("| " + " | ".join(f"{header:<{width}}" for header, width in zip(headers, col_widths)) + " |")
        print("+" + "+".join("-" * (width + 2) for width in col_widths) + "+")
        
        # Print rows
        for course in courses:
            row = [course["course_id"], course["title"], course["prof_id"], str(course["capacity"])]
            print("| " + " | ".join(f"{item:<{width}}" for item, width in zip(row, col_widths)) + " |")
        
        # Print bottom border
        print("+" + "+".join("-" * (width + 2) for width in col_widths) + "+")

    def request_thesis(self):
        """Handle thesis enrollment request."""
        self.show_courses()
        course_id = input("Course ID: ")
        courses = self.db.load_prof()
        result1 = self.db.search_prof_by_course_id(course_id)
        if result1 is None:
            print("Invalid course!")
            return
        if result1["capacity"] <= 0:
            print("No thesis course available with remaining capacity!")
            return
        
        requests = self.db.load_thesis_request()
        result2 = self.db.search_thesis_request_by_stu_id(self.current_user["id"])
        if result2 is not None:
            if result2["status"] == "pending":
                print("You have a pending request!")
                return

        request_id = generate_id()
        date_info = datetime.now().strftime('%Y-%m-%d')
        enrollment_request = Request(request_id, "enrollment", self.current_user["id"] ,course_id, date_info, status="pending")

        thesis_request = self.db.load_thesis_request()
        thesis_request.append(enrollment_request.data_to_dictionary())
        self.db.save_thesis_request(thesis_request)
        print("Request submitted!")

    def view_thesis_request_status(self):
        thesis_request = self.db.load_thesis_request()
        data = self.db.search_by_field('thesis_request', 'stu_id', self.current_user["id"])
        if data is not None:
            columns = list(data[0].keys())
            col_widths = {}
            for col in columns:
                max_len = max(len(str(row[col])) for row in data)
                col_widths[col] = max(max_len, len(col))

            def print_row(row_dict, is_header=False):
                row = []
                for col in columns:
                    text = col if is_header else str(row_dict[col])
                    row.append(text.ljust(col_widths[col]))
                print(" | ".join(row))

            def print_separator():
                parts = ["-" * col_widths[col] for col in columns]
                print("-+-".join(parts))

            print_row({}, is_header=True)
            print_separator()
            for row in data:
                print_row(row)

            return

        print("there is no request exist!")

    def request_defense(self):
        """Handle defense request submission."""

        def check_file_format(file_path, expected_format):
            mime_type, _ = mimetypes.guess_type(file_path)
            if expected_format == 'pdf' and mime_type == 'application/pdf':
                return True
            elif expected_format == 'jpeg' and mime_type in ['image/jpeg', 'image/jpg']:
                return True
            return False

        # Function to upload and validate files
        def upload_and_validate_file(prompt, expected_format, thesis_id, file_type):
            root = tk.Tk()
            root.withdraw()  # Hide the main tkinter window
            print(prompt)
            file_path = filedialog.askopenfilename()  # Open file selection dialog
            root.destroy()
            
            if not file_path:
                print(f"No file selected for {file_type}.")
                return None
            
            # Check file format
            if not check_file_format(file_path, expected_format):
                print(f"Error: The {file_type} file must be in {expected_format.upper()} format.")
                return None
            
            # Create destination directory
            destination_dir = f'files/theses_files/thesis_{thesis_id}'
            os.makedirs(destination_dir, exist_ok=True)
            
            # Destination file name
            file_ext = os.path.splitext(file_path)[1]
            destination_path = os.path.join(destination_dir, f"{file_type}{file_ext}")
            
            # Copy file to destination
            try:
                with open(file_path, 'rb') as src_file, open(destination_path, 'wb') as dst_file:
                    dst_file.write(src_file.read())
                print(f"{file_type} file successfully saved: {destination_path}")
                return destination_path
            except Exception as e:
                print(f"Error saving {file_type} file: {e}")
                return None

        student_info = self.db.load_stu()
        thesis_info = self.db.load_thesis()
        thesis_request_info = self.db.load_thesis_request()
        found = False
        accepted = False

        for item in thesis_info:
            if item["stu_id"]==self.current_user["id"]:
                
                found= True
            
        if not found:
            print("You have no thesis!")
            return

        for item in thesis_request_info:
            if item["status"] ==  "Accepted":
                request_date = item["date"]
                accepted = True
                break
                
        if not accepted :
            print("You have no approved thesis requests!")
            return
        
        #check can student request or not according to past at least 3 month
        request_date = datetime.strptime(request_date, '%Y-%m-%d')
        can_request_defense = (  datetime.now() - request_date ).days >= 90

        if can_request_defense:
            for record in thesis_info:
                if record['stu_id'] == self.current_user["id"]:
                    print(f"please upload your thesis files in each step")
                    record['title'] = input("(title): ")
                    record['abstract'] = input("(abstract): ")
                    keywords = input("Keywords (separate with commas): ")
                    record['keyword'] = [kw.strip() for kw in keywords.split(',') if kw.strip()]
                    #os.makedirs(f'files/theses_files/thesis_{record["thesis_id"]}', exist_ok=True)
                    record['text_path'] = upload_and_validate_file(
                    "Please select the thesis text PDF file:", 
                    'pdf', record["thesis_id"], 'text')

                    record['front_page_path'] = upload_and_validate_file(
                    "Please select the front page JPEG file:", 
                    'jpeg', record["thesis_id"], 'front_page')
                
                    record['back_page_path'] = upload_and_validate_file(
                    "Please select the back page JPEG file:", 
                    'jpeg', record["thesis_id"], 'back_page')

                    record["defense_request_date"]=datetime.now().strftime('%Y-%m-%d')

                    # Check if all files were uploaded
                    if None in [record['text_path'], record['front_page_path'], record['back_page_path']]:
                        print("Error: All files must be uploaded correctly. Changes will not be saved.")
                        return
                    
                    defense_request_info = self.db.load_defense_request()
                    request_id = generate_id()
                    date_info = datetime.now().strftime('%Y-%m-%d')
                    defense_request = Request(request_id, "defense", self.current_user["id"] , record["course_id"], date_info , status="pending")
                    defense_request_info.append(defense_request.data_to_dictionary())
                    self.db.save_defense_request(defense_request_info)
            self.db.save_thesis(thesis_info)
            print("Defense request submitted!")
            
                
        else:
            print("At least 3 months must have passed!")
            return
        
    def view_approve_requests(self):
        #data = self.db.load_thesis_request()
        data = self.db.search_by_field('thesis_request', "course_id", self.current_user["course_id"])
        #print(f"self.current_user['course_id'] ---->{self.current_user["course_id"]}")
        #print(type(data))
        def show_request():
                print("\n")
                columns = list(data[0].keys())
                col_widths = {}
                for col in columns:
                    max_len = max(len(str(row[col])) for row in data)
                    col_widths[col] = max(max_len, len(col))

                def print_row(row_dict, is_header=False):
                    row = []
                    for col in columns:
                        text = col if is_header else str(row_dict[col])
                        row.append(text.ljust(col_widths[col]))
                    print(" | ".join(row))

                def print_separator():
                    parts = ["-" * col_widths[col] for col in columns]
                    print("-+-".join(parts))

                print_row({}, is_header=True)
                print_separator()
                for row in data:
                    print_row(row)
                    
        
        if len(data)>0:

            while(True):
                show_request()
                print("\n1.Answering requests\n2.Exit")
                choice =input("select:") 
                if choice == "1":
                    request_id = input("Request ID for approval/rejection: ")
                    found = False

                    for item in data:
                        if item["request_id"] == request_id:
                            found = True

                    if not found:
                        print("Invalid request!")
                        continue
                        
                    
                    action = input("Approve (y) or Reject (n): ")
                    if action.lower() == 'y':
                        for item in data:
                            if item["request_id"] == request_id:
                                item["status"]="Accepted"
                                active_student_id = item["stu_id"]
                                break
                                
                        prof_info = self.db.load_prof()
                        for item in prof_info:
                            if item["course_id"]==self.current_user["course_id"]:
                                item["capacity"] -=1

                    
                        self.db.save_thesis_request(data)
                        self.db.save_prof(prof_info)
                        thesis_data = self.db.load_thesis()
                        #creat thesis object for the student
                        thesis_info = Thesis(   thesis_id = generate_id() ,
                                                course_id = self.current_user["course_id"] ,
                                                prof_id =self.current_user["prof_id"],
                                                stu_id= active_student_id,
                                                supervisor_id=self.current_user["prof_id"])
                        thesis_data.append(thesis_info.thesis_info_to_dic())
                        self.db.save_thesis(thesis_data)
                                                

                    


                    if action.lower() == 'n':
                        for item in data:
                            if item["request_id"] == request_id:
                                item["status"]="Rejected"
                                break
                        self.db.save_thesis_request(data)
                        

                if choice == "2":
                    break     

        else:
            print("there is no request exist!")

    def manage_defense_requests(self):
        data = self.db.search_by_field('defense_request', "course_id", self.current_user["course_id"])

        def show_defence_request():
            columns = list(data[0].keys())
            
            col_widths = {}
            for col in columns:
                max_len = max(len(str(row[col])) for row in data)
                col_widths[col] = max(max_len, len(col))

            def print_row(row_dict, is_header=False):
                row = []
                for col in columns:
                    text = col if is_header else str(row_dict[col])
                    row.append(text.ljust(col_widths[col]))
                print(" | ".join(row))

            def print_separator():
                parts = ["-" * col_widths[col] for col in columns]
                print("-+-".join(parts))

            print_row({}, is_header=True)
            print_separator()
            for row in data:
                print_row(row)
            print()

        if len(data)>0:
            while(True):
                show_defence_request()
                print("\n1.Answering requests\n2.Exit")
                choice =input("select:") 
                if choice == "1":
                    request_id = input("Request ID for approval/rejection: ")
                    found = False

                    for item in data:
                        if item["request_id"] == request_id:
                            found = True

                    if not found:
                        print("Invalid request!")
                        continue

                    action = input("Approve (y) or Reject (n): ")
                    if action.lower() == 'y':
                        for item in data:
                            if item["request_id"] == request_id:
                                item["status"]="Accepted"
                                active_student_id = item["stu_id"]
                                break
                    
                        defense_date = input("Defense date (YYYY-MM-DD): ")
                        try:
                            datetime.strptime(defense_date, '%Y-%m-%d')
                            if datetime.strptime(defense_date, '%Y-%m-%d') <= datetime.now():
                                print("Defense date must be in the future!")
                                return
                        except ValueError:
                            print("Invalid date format!")
                            return
                        
                        internal_judge = input("Internal Reviewer ID: ")
                        external_judge = input("External Reviewer ID: ")
                        attendees = input("attendees (separate with commas): ")

                        result1 = self.db.search_prof_by_prof_id(internal_judge)
                        result2 = self.db.search_prof_by_prof_id(external_judge)

                        if result1 is None:
                            print("Invalid prof id for internal judge ! ")
                            return
                        if result2 is None:
                            print("Invalid prof id for external judge ! ")
                            return
                        
                        if result1["judging_capacity"] <= 0 or result2["judging_capacity"] <= 0:
                            print("these professors do not have capicity!")
                            return

                        prof_info = self.db.load_prof()
                        for item in prof_info:
                            if item["prof_id"]==internal_judge:
                                item["judging_capacity"] -=1

                            if item["prof_id"]==external_judge:
                                item["judging_capacity"] -=1

                        self.db.save_prof(prof_info)
                        self.db.save_defense_request(data)


                        thesis_info = self.db.load_thesis()
                        for item in thesis_info:
                            if item["stu_id"]== active_student_id:
                                item["defense_date"]=defense_date
                                item["internal_judge"]=internal_judge
                                item["external_judge"]=external_judge
                                item["attendees"]=[kw.strip() for kw in attendees.split(',') if kw.strip()]
                                
                        self.db.save_thesis(thesis_info)


                    if action.lower() == 'n':
                        for item in data:
                            if item["request_id"] == request_id:
                                item["status"]="Rejected"
                                break
                        self.db.save_defense_request(data)


                if choice == "2":
                    break
        else:
            print("there is no defense request")

    def view_defense_request_status(self):

        def show_defence_request():
            columns = list(data[0].keys())
            
            col_widths = {}
            for col in columns:
                max_len = max(len(str(row[col])) for row in data)
                col_widths[col] = max(max_len, len(col))

            def print_row(row_dict, is_header=False):
                row = []
                for col in columns:
                    text = col if is_header else str(row_dict[col])
                    row.append(text.ljust(col_widths[col]))
                print(" | ".join(row))

            def print_separator():
                parts = ["-" * col_widths[col] for col in columns]
                print("-+-".join(parts))

            print_row({}, is_header=True)
            print_separator()
            for row in data:
                print_row(row)
            print()

        data = self.db.search_by_field('defense_request', "stu_id", self.current_user["id"])
        if len(data)>0:
            show_defence_request()
        else:
            print("there is no defence request!")

    def change_password_stu(self):
        """Change user password."""
        new_password = input("new password: ")
        stu_info = self.db.load_stu()
        for item in stu_info:
            if item["id"]==self.current_user["id"]:
                item["password"]= new_password
                break
        self.db.save_stu(stu_info)
        print("Password changed!")

    def change_password_prof(self):
        """Change user password."""
        new_password = input("new password: ")
        prof_info = self.db.load_prof()
        for item in prof_info:
            if item["prof_id"]==self.current_user["prof_id"]:
                item["password"]= new_password
                break
        self.db.save_prof(prof_info)
        print("Password changed!")

    def submit_score(self):
        """Submit score as a judge."""
        def calculate_grade(score):
            """Convert numerical score to letter grade (الف, ب, ج, د)."""
            if score >= 17:
                return "الف"
            elif score >= 13:
                return "ب"
            elif score >= 10:
                return "ج"
            else:
                return "د"
        

        def cal_final_score(dic):
            total = sum(dic.values())  # جمع مقادیر
            return total / 3.0

        print("\nPlease enter your role to submit the score\n1. supervisor\n2. internal_judge\n3. external_judge")
        role= input("select: ")
        thesis_info = self.db.load_thesis()
        if role=="1":
            
            if len(thesis_info)<=0:
                print("No thesis available for grading!")
                return
            else:
                while(True):
                    found = False
                    for i in thesis_info:
                        if i["prof_id"]==self.current_user["prof_id"]:
                            print(f"thesis id: {i["thesis_id"]}")
                            found = True

                    if not found:
                        print("you have no thesis to scoring as this role.")
                        return
                    
                    for i in thesis_info:
                        if datetime.strptime(i["defense_date"], '%Y-%m-%d') > datetime.now():
                            print("it is not time for the defense yet.")
                            return

                    print("\n1.Answering requests\n2.Exit")
                    choice =input("select:") 
                    if choice == "1":
                        thesis_id = input("thesis ID for scoring: ")
                        score = float(input("grade (0-20): "))
                        if not 0 <= score <= 20:
                            print("Grade must be between 0 and 20!")
                            return

                        for item in thesis_info:
                            if item["thesis_id"]==thesis_id and item["prof_id"]==self.current_user["prof_id"]:
                                item["scores"]["supervisor"]=score
                        self.db.save_thesis(thesis_info)

                        prof_info = self.db.load_prof()
                        for i in prof_info:
                            if i["prof_id"]==self.current_user["prof_id"] :
                                i["capacity"]+=1
                        self.db.save_prof(prof_info)

                    if choice == "2":
                        break

        if role=="2":
            if len(thesis_info)<=0:
                print("No thesis available for grading!")
                return
            else:
                while(True):
                    found = False
                    for i in thesis_info:
                        if i["internal_judge"]==self.current_user["prof_id"]:
                            print(f"thesis id: {i["thesis_id"]}")
                            found = True

                    if not found:
                        print("you have no thesis to scoring as this role.")
                        return

                    for i in thesis_info:
                        if datetime.strptime(i["defense_date"], '%Y-%m-%d') > datetime.now():
                            print("it is not time for the defense yet.")
                            return

                    print("\n1.Answering requests\n2.Exit")
                    choice =input("select:") 
                    if choice == "1":
                        thesis_id = input("thesis ID for scoring: ")
                        score = float(input("grade (0-20): "))
                        if not 0 <= score <= 20:
                            print("Grade must be between 0 and 20!")
                            return

                        for item in thesis_info:
                            if item["thesis_id"]==thesis_id and item["internal_judge"]==self.current_user["prof_id"]:
                                item["scores"]["internal_judge"]=score
                        self.db.save_thesis(thesis_info)

                        prof_info = self.db.load_prof()
                        for i in prof_info:
                            if i["prof_id"]==self.current_user["prof_id"] :
                                i["judging_capacity"]+=1
                        self.db.save_prof(prof_info)

                    if choice == "2":
                        break
        
        if role=="3":
            if len(thesis_info)<=0:
                print("No thesis available for grading!")
                return
            else:
                while(True):
                    found = False
                    for i in thesis_info:
                        if i["external_judge"]==self.current_user["prof_id"]:
                            print(f"thesis id: {i["thesis_id"]}")
                            found = True

                    if not found:
                        print("you have no thesis to scoring as this role.")
                        return

                    for i in thesis_info:
                        if datetime.strptime(i["defense_date"], '%Y-%m-%d') > datetime.now():
                            print("it is not time for the defense yet.")
                            return

                    print("\n1.Answering requests\n2.Exit")
                    choice =input("select:") 
                    if choice == "1":
                        thesis_id = input("thesis ID for scoring: ")
                        score = float(input("grade (0-20): "))
                        if not 0 <= score <= 20:
                            print("Grade must be between 0 and 20!")
                            return

                        for item in thesis_info:
                            if item["thesis_id"]==thesis_id and item["external_judge"]==self.current_user["prof_id"]:
                                item["scores"]["external_judge"]=score
                        self.db.save_thesis(thesis_info)

                        prof_info = self.db.load_prof()
                        for i in prof_info:
                            if i["prof_id"]==self.current_user["prof_id"] :
                                i["judging_capacity"]+=1
                        self.db.save_prof(prof_info)

                    if choice == "2":
                        break
            
        
        for i in thesis_info:
            if len(i["scores"])==3:
                final_score = cal_final_score(i["scores"])
                i["grade"]=calculate_grade(final_score)
                i["result"]="Re-defense" if final_score < 10 else "Defense Done"

        self.db.save_thesis(thesis_info)
       
    def search_theses(self):
        print("\nplease choise search key :")
        print("1. search by title\n2. search by profesor id")
        print("3. search by keywords\n4. search by author")
        print("5. search by defence year\n6. search by judge")