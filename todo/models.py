from django.db import models
from django.contrib.auth.models import User


class Todo(models.Model):
    title = models.CharField(max_length=100)
    memo = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    datecompleted = models.DateTimeField(null=True, blank=True)
    important = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.title


# class BookAppointment(models.Model):
#     appointment_date = models.DateField()
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#
#     def __str__(self):
#         return self.appointment_date.strftime('%Y-%m-%d')
class BookAppointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    appointment_date = models.DateTimeField()




    def __str__(self):
        return self.appointment_date.strftime('%Y-%m-%d %H:%M:%S')

    # def save(self, *args, **kwargs):
    #     self.appointment_date = self.appointment_date.strftime('%Y-%m-%d %H:%M:%S')
    #     super(BookAppointment, self).save(*args, **kwargs)
