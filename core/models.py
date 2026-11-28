from django.db import models
from accounts.models import CustomUser


class Category(models.Model):
    name = models.CharField(max_length=100)
    desc = models.TextField(null=True,blank=True)

    def __str__(self):
        return self.name

    
class Course(models.Model):
    STATUS_CHOICES = [
    ("pending","Pending"),
    ("approved","Approved"),
    ("rejected","Rejected")
    ]
    price = models.IntegerField(default=0)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default="pending")
    name = models.CharField(max_length=100)
    desc = models.TextField()
    author = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="courses")
    author_desc = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    category = models.ForeignKey(Category,on_delete=models.CASCADE,related_name="courses",null=True,blank=True)

    def __str__(self):
        return self.name


class Lesson(models.Model):
    title = models.CharField(max_length=100)
    desc = models.TextField()
    video = models.FileField(upload_to="files/")
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(CustomUser,on_delete=models.CASCADE)
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name="lessons")

    def __str__(self):
        return f"{self.title} {self.course}"

class Payments(models.Model):
    TYPE = (
        ("credit card","CREDIT CARD"),
        ("cash","CASH"),
        ("bank transfer","BANK TRANSFER"),
        ("balance", "Balance"),
    )
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name="payments")
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name="payments")
    type = models.CharField(choices=TYPE,max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} {self.course}"
