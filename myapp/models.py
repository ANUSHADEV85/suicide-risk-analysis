from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Usertable(models.Model):
    name = models.CharField(max_length=200)
    place = models.CharField(max_length=200)
    post=models.CharField(max_length=200)
    email=models.CharField(max_length=200)
    photo=models.FileField(default='default')
    phone=models.BigIntegerField()
    LOGIN=models.ForeignKey(User,on_delete=models.CASCADE,default=2)


class Complaint(models.Model):
    complaint=models.TextField()
    date=models.DateField()
    reply=models.TextField()
    USER=models.ForeignKey(Usertable,on_delete=models.CASCADE)

class feedback_table(models.Model):
    feedback=models.TextField()
    date=models.DateField()
    rating=models.FloatField()
    USER=models.ForeignKey(Usertable,on_delete=models.CASCADE)

class uploadpost(models.Model):
    USER = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    date = models.DateField()
    post = models.FileField()
    caption=models.CharField(max_length=500)
    depression_stage = models.CharField(max_length=100, default='Normal')



class addfriends(models.Model):
    FROM = models.ForeignKey(Usertable, on_delete=models.CASCADE,related_name="From")
    TO = models.ForeignKey(Usertable, on_delete=models.CASCADE,related_name="To")
    status = models.CharField(max_length=15, default='pending')


class like(models.Model):
    USERID = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    UPLOADPOST = models.ForeignKey(uploadpost, on_delete=models.CASCADE)
    like_dislike = models.CharField(max_length=100)

class comment(models.Model):
    USERID = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    UPLOADPOST = models.ForeignKey(uploadpost, on_delete=models.CASCADE)
    comment = models.CharField(max_length=500)
    date = models.DateField()
    status = models.CharField(max_length=500)

class Request(models.Model):
    FROM = models.ForeignKey(Usertable, on_delete=models.CASCADE,related_name="frm")
    TO = models.ForeignKey(Usertable, on_delete=models.CASCADE,related_name="touser")
    date = models.DateField()
    status = models.CharField(max_length=100)

class CommentReply(models.Model):
    USERID = models.ForeignKey(Usertable, on_delete=models.CASCADE)
    COMMENT = models.ForeignKey(comment, on_delete=models.CASCADE)
    reply = models.CharField(max_length=500)
    date = models.DateField()
    time = models.TimeField()

