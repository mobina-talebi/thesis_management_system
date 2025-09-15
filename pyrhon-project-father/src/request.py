class Request:
    def __init__(self, request_id, type, stu_id,course_id, date, status="pending"):
        self.request_id = request_id
        self.type = type
        self.stu_id = stu_id
        self.course_id = course_id
        self.date = date
        self.status = status

    def data_to_dictionary(self):
        return{
        "request_id": self.request_id,
        "type": self.type,
        "stu_id": self.stu_id,
        "course_id": self.course_id,
        "date": self.date,
        "status": self.status}
            
        