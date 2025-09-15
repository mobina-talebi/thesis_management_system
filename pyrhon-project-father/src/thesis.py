class Thesis:
    def __init__(self, thesis_id, course_id,prof_id ,stu_id, title="", abstract="", keywords=None, 
                 text_path="", front_page_path="", back_page_path="", defense_request_date=None,
                 defense_date=None, internal_judge=None, external_judge=None, supervisor_id=None,
                 attendees=None, scores=None, result="", grade=""):
        self.thesis_id = thesis_id
        self.course_id = course_id
        self.prof_id = prof_id
        self.stu_id = stu_id
        self.title = title
        self.abstract = abstract
        self.keywords = keywords or []
        self.text_path = text_path
        self.front_page_path = front_page_path
        self.back_page_path = back_page_path
        self.defense_request_date = defense_request_date
        self.defense_date = defense_date
        self.internal_judge = internal_judge
        self.external_judge = external_judge
        self.supervisor_id = supervisor_id
        self.attendees = attendees or []
        self.scores = scores or {}
        self.result = result
        self.grade = grade


    def thesis_info_to_dic(self):
        return{"thesis_id":self.thesis_id ,
        "course_id" :self.course_id ,
        "prof_id":self.prof_id ,
        "stu_id":self.stu_id ,
        "title":self.title ,
        "abstract":self.abstract ,
        "keyword":self.keywords ,
        "text_path":self.text_path ,
        "front_page_path":self.front_page_path ,
        "back_page_path":self.back_page_path ,
        "defense_request_date":self.defense_request_date ,
        "defense_date":self.defense_date ,
        "internal_judge":self.internal_judge ,
        "external_judge":self.external_judge ,
        "supervisor_id":self.supervisor_id ,
        "attendees":self.attendees ,
        "scores":self.scores ,
        "result":self.result ,
        "grade":self.grade }
        