import json
import os

class DatabaseManager:
    def __init__(self, data_dir='data'):
        """
        Initializes the DatabaseManager with the base directory for data files.
        
        Args:
            data_dir (str): The base directory where JSON files are stored (default: 'data').
        """
        self.file_paths = {
            'stu': os.path.join(data_dir, 'stu.json'),
            'prof': os.path.join(data_dir, 'prof.json'),
            'thesis': os.path.join(data_dir, 'thesis.json'),
            'thesis_request': os.path.join(data_dir, 'thesis_request.json'),
            'defense_request': os.path.join(data_dir, 'defense_request.json')
        }

    def _load(self, db_name):
        """
        Private method to load data from a JSON file.
        
        Args:
            db_name (str): The name of the database (e.g., 'stu', 'prof').
        
        Returns:
            list: List of dictionaries from the JSON file.
        """
        file_path = self.file_paths.get(db_name)
        if not file_path:
            raise ValueError(f"Invalid database name: {db_name}")
        
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as file:
                    return json.load(file)
            else:
                print(f"File {file_path} not found. Returning empty list.")
                return []
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON in {file_path}: {e}")
            return []
        except Exception as e:
            print(f"Error loading {db_name} database: {e}")
            return []

    def _save(self, db_name, data):
        """
        Private method to save data to a JSON file.
        
        Args:
            db_name (str): The name of the database (e.g., 'stu', 'prof').
            data (list): List of dictionaries to save.
        """
        file_path = self.file_paths.get(db_name)
        if not file_path:
            raise ValueError(f"Invalid database name: {db_name}")
        
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
            print(f"{db_name.capitalize()} database successfully saved to {file_path}")
        except Exception as e:
            print(f"Error saving {db_name} database: {e}")

    # Generic search method
    def _search(self, db_name, key, value):
        """
        Generic search method to find records in a database by key-value pair.
        
        Args:
            db_name (str): The name of the database (e.g., 'stu', 'prof').
            key (str): The field name to search by (e.g., 'id', 'course_id').
            value: The value to search for.
        
        Returns:
            list: List of matching records.
        """
        data = self._load(db_name)
        return [record for record in data if record.get(key) == value]

    # Student database methods
    def load_stu(self):
        """Loads the student database."""
        return self._load('stu')

    def save_stu(self, data):
        """Saves the student database."""
        self._save('stu', data)

    def search_stu_by_id(self, student_id):
        """
        Searches the student database by student ID.
        
        Args:
            student_id (str): The student ID to search for.
        
        Returns:
            dict or None: The matching student record, or None if not found.
        """
        results = self._search('stu', 'id', student_id)
        return results[0] if results else None

    # Professor database methods
    def load_prof(self):
        """Loads the professor database."""
        return self._load('prof')

    def save_prof(self, data):
        """Saves the professor database."""
        
        self._save('prof', data)

    def search_prof_by_course_id(self, course_id):
        """
        Searches the professor database by course ID.
        
        Args:
            course_id (str): The course ID to search for.
        
        Returns:
            dict or None: The matching professor record, or None if not found.
        """
        results = self._search('prof', 'course_id', course_id)
        return results[0] if results else None

    def search_prof_by_prof_id(self, prof_id):
        """
        Searches the professor database by professor ID.
        
        Args:
            prof_id (str): The professor ID to search for.
        
        Returns:
            dict or None: The matching professor record, or None if not found.
        """
        results = self._search('prof', 'prof_id', prof_id)
        return results[0] if results else None

    # Thesis database methods
    def load_thesis(self):
        """Loads the thesis database."""
        return self._load('thesis')

    def save_thesis(self, data):
        """Saves the thesis database."""
        self._save('thesis', data)

    def search_thesis_by_id(self, thesis_id):
        """
        Searches the thesis database by thesis ID.
        
        Args:
            thesis_id (str): The thesis ID to search for.
        
        Returns:
            dict or None: The matching thesis record, or None if not found.
        """
        results = self._search('thesis', 'thesis_id', thesis_id)
        return results[0] if results else None

    # Thesis request database methods
    def load_thesis_request(self):
        """Loads the thesis request database."""
        return self._load('thesis_request')

    def save_thesis_request(self, data):
        """Saves the thesis request database."""
        
        self._save('thesis_request', data)

    def search_thesis_request_by_id(self, request_id):
        """
        Searches the thesis request database by request ID.
        
        Args:
            request_id (str): The request ID to search for.
        
        Returns:
            dict or None: The matching thesis request record, or None if not found.
        """
        results = self._search('thesis_request', 'request_id', request_id)
        return results[0] if results else None
    
    def search_thesis_request_by_stu_id(self, student_id ):
        """
        Searches the thesis request database by student_id.
        
        Args:
            student_id (str): The request ID to search for.
        
        Returns:
            dict or None: The matching thesis request record, or None if not found.
        """
        results = self._search('thesis_request', 'stu_id', student_id)
        return results[0] if results else None


    # Defense request database methods
    def load_defense_request(self):
        """Loads the defense request database."""
        return self._load('defense_request')

    def save_defense_request(self, data):
        """Saves the defense request database."""
        self._save('defense_request', data)

    def search_defense_request_by_id(self, request_id):
        """
        Searches the defense request database by request ID.
        
        Args:
            request_id (str): The request ID to search for.
        
        Returns:
            dict or None: The matching defense request record, or None if not found.
        """
        results = self._search('defense_request', 'request_id', request_id)
        return results[0] if results else None

    # Generic search for any field in any database
    def search_by_field(self, db_name, key, value):
        """
        Searches any database by any field and value.
        
        Args:
            db_name (str): The name of the database (e.g., 'stu', 'prof').
            key (str): The field name to search by.
            value: The value to search for.
        
        Returns:
            list: List of matching records.
        """
        return self._search(db_name, key, value)

# Example usage foe test:
'''
if __name__ == "__main__":
    db_manager = DatabaseManager(data_dir='data')
    
    # Load student database
    students = db_manager.load_stu()
    print(f"Loaded {len(students)} students.")
    
    # Example: Add a new student
    if students:
        new_student = {"id": "1031", "password": "NewPass123"}
        students.append(new_student)
        db_manager.save_stu(students)

    # Search for a student by ID
    student = db_manager.search_stu_by_id("1001")
    print(f"Student with ID 1001: {student}")

    # Load professor database
    professors = db_manager.load_prof()
    print(f"Loaded {len(professors)} professors.")
    
    # Example: Update a professor
    if professors:
        for prof in professors:
            if prof["course_id"] == "3001":
                prof["password"] = "UpdatedPass456"
        db_manager.save_prof(professors)
    
    # Search for a professor by course ID
    professor = db_manager.search_prof_by_course_id("3001")
    print(f"Professor with course ID 3001: {professor}")
    
    
     # Load professor database
    professors = db_manager.load_prof()
    print(f"Loaded {len(professors)} professors.")
    
    # Example: Update a professor
    if professors:
        for prof in professors:
            if prof["course_id"] == "3001":
                prof["password"] = "UpdatedPass456"
        db_manager.save_prof(professors)
    

    # Search for a professor by professor ID
    professor = db_manager.search_prof_by_prof_id("2001")
    print(f"Professor with prof ID 2001: {professor}")

    
    # Search for a thesis by thesis ID (assuming thesis.json has data)
    thesis = db_manager.search_thesis_by_id("T001")
    print(f"Thesis with ID T001: {thesis}")

    
    # Generic search example (e.g., search prof.json by year)
    profs_by_year = db_manager.search_by_field('prof', 'year', 2025)
    print(f"Professors in year 2025: {len(profs_by_year)} found")'''
    