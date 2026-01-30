from django.db import models
# Create your models here.
class Requirement(models.Model):
    id_requirement = models.AutoField(primary_key=True)
    requirement_question = models.CharField(max_length=255)
    reverse_binary = models.IntegerField()
    right_way = models.CharField(max_length=255)
    wrong_way = models.CharField(max_length=255)
    requirement_def = models.CharField(max_length=255)

    def __str__(self):
        return f"Id_Requirement: {self.id_requirement}, Question: {self.requirement_question}, Binary: {self.reverse_binary}, Right_Way: {self.right_way}, Wrong_Way: {self.wrong_way}, Requirement_Def: {self.requirement_def}"

class Photo(models.Model):
    id_photo = models.AutoField(primary_key=True)
    url_photo = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.id_photo} - {self.url_photo}"

class Evaluation(models.Model):
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE)
    requirement = models.ForeignKey(Requirement, on_delete=models.CASCADE)
    FirstEvaluation = models.IntegerField(default=-1)
    SecondEvaluation = models.IntegerField(default=-1)
    ThirdEvaluation = models.IntegerField(default=-1)
    FinalEvaluation = models.IntegerField(default=-1)

    def __str__(self):
        return f"Photo: {self.photo.id_photo}, Requirement: {self.requirement.id_requirement}, First: {self.FirstEvaluation}, Second: {self.SecondEvaluation}, Third: {self.ThirdEvaluation}, Final: {self.FinalEvaluation}"


class Timestamp(models.Model):
    id_timestamp = models.AutoField(primary_key=True)
    start_time = models.DateTimeField()
    first_requirement_time = models.DateTimeField()
    second_requirement_time = models.DateTimeField()

    def __str__(self):
        return f"Id_Timestamp: {self.id_timestamp}, Start_Time: {self.start_time}, First_Requirement_Time: {self.first_requirement_time}, Second_Requirement_Time: {self.second_requirement_time}"