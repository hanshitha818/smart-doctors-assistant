##use following link 
##https://medium.com/@prathamanchan22/send-text-message-sms-in-python-using-fast2sms-a1399e863552
import datetime
import pytz
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.contrib.auth import login, logout, authenticate
from .forms import TodoForm
from .models import Todo, BookAppointment
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from gtts import gTTS
import speech_recognition as sr

import os

from .FACE_DETECTION import save_image
from .Face_Recognitions import face_id
import requests
import EMAIL
import random
import pyttsx3
from playsound import playsound
import gtts


def home(request):
    return render(request, 'todo/home.html')


def signupuser(request):
    if request.method == 'GET':
        return render(request, 'todo/signupuser.html', {'form': UserCreationForm()})
    else:
        if request.POST['password1'] == request.POST['password2']:
            try:
                user = User.objects.create_user(request.POST['username'], password=request.POST['password1'],
                                                email=(request.POST['mail']).replace(" ", ""))

                FD = save_image(request.POST['username'])
                member = User.objects.get(username=request.POST['username'])
                uId = member.id
                date = datetime.datetime.now() + datetime.timedelta(minutes=2);
                appointment = BookAppointment(user_id=uId,
                                              appointment_date=date)
                appointment.save()
                email = member.email
                app_tok_details = BookAppointment.objects.get(user_id=member.id)
                app_token = app_tok_details.id
                print(email)
                EMAIL.send_mail(
                    "You have booked an appointment at : " + str(date) + " Please log in at this time.",
                    email, app_token, True)
                print("email sent for appointment confirmation")
                if (FD == 1):
                    user.save()
                    login(request, user)
                    return render(request, 'todo/bookappointment.html')
                else:
                    return render(request, 'todo/signupuser.html',
                                  {'form': UserCreationForm(), 'error': 'Connect camera properly'})

            except IntegrityError:
                return render(request, 'todo/signupuser.html', {'form': UserCreationForm(),
                                                                'error': 'That username has already been taken. Please choose a new username'})
        else:
            return render(request, 'todo/signupuser.html',
                          {'form': UserCreationForm(), 'error': 'Passwords did not match'})


def text_to_speech(request, text):
    language = 'en'
    myobj = gtts.gTTS(text=text, lang=language, slow=False)
    myobj.save("welcome.mp3")
    playsound("welcome.mp3")
    os.remove("welcome.mp3")
    return HttpResponse("success")


def speech_to_text(request):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        print("Please say something")
        audio = r.listen(source)
        print("Recognizing Now .... ")
        # recognize speech using google
        try:
            print("You have said \n" + r.recognize_google(audio))
            print("Audio Recorded Successfully \n ")
            data = {'text': r.recognize_google(audio)}
            return JsonResponse(data)
        except Exception as e:
            print(e)
            data = {'text': 'Unable to Recognize'}
            return JsonResponse(data)


def loginuser(request):
    if request.method == 'GET':
        return render(request, 'todo/loginuser.html', {'form': AuthenticationForm()})
    else:
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user is None:
            return render(request, 'todo/loginuser.html',
                          {'form': AuthenticationForm(), 'error': 'Invalid UserName or password'})
        else:
            login(request, user)
            uid = request.user.id
            try:
                app = BookAppointment.objects.get(user_id=uid)
            except BookAppointment.DoesNotExist:
                app = None
            if app:
                booked_time = app.appointment_date
                # li = booked_time.strip()
                curr_time = str(datetime.datetime.now())
                booked_time = str(booked_time)
                cur_list = curr_time.split(' ')
                cur_date = cur_list[0]
                cur_time = cur_list[1]
                cur_time = cur_time[:8]
                curr_time = cur_date + ' ' + cur_time
                curr_time = datetime.datetime.strptime(curr_time, '%Y-%m-%d %H:%M:%S')
                booked_list = booked_time.split(' ')
                boo_date = booked_list[0]
                boo_time = booked_list[1]
                boo_time = boo_time[:8]
                booked_time = boo_date + ' ' + boo_time
                booked_time = datetime.datetime.strptime(booked_time, '%Y-%m-%d %H:%M:%S')

                # curr_time = utc.localize(app.appointment_date)
                # booked_time = utc.localize(datetime.datetime.now())
                if booked_time and curr_time < booked_time:
                    return render(request, 'todo/loginuser.html',
                                  {'form': AuthenticationForm(), 'error': 'your appointment is booked at : ' + str(
                                      booked_time) + " please login at that time"})
                return redirect('currenttodos')

            # phone_num = request.user.email
            # print(phone_num)
            # OTP = random.randint(1111, 9999)
            # send_otp = 1  # set to zero if do not want to send SMS
            # EMAIL.send_mail("OTP of your Secured Login system is : " + str(OTP), phone_num)

            # if(send_otp == 1):
            #     url = "https://www.fast2sms.com/dev/bulk"

            #     payload = "sender_id=FSTSMS&message= OTP for system" + str(OTP) + "&language=english&route=p&numbers=9890993809," + str(phone_num) 

            #     headers = {
            #     'authorization': "0X26WLpVr9YMgkSIh37qBd4btmaFnxuj1Zi8CTzUHlJQOwfsvcs3CRJL5mbAd9wOBKrN16SXfZogtu28",
            #     'Content-Type': "application/x-www-form-urlencoded",
            #     'Cache-Control': "no-cache",
            #     }

            #     response = requests.request("POST", url, data=payload, headers=headers)
            #     print(response.text)

            # print(OTP)
            # f = open("generated_otp.txt", "w")
            # f.write(str(OTP))
            # f.close()
            return render(request, 'todo/loginuser.html',
                          {'form': AuthenticationForm(), 'error': 'Invalid UserName or password'})


@login_required
def logoutuser(request):
    if request.method == 'POST':
        un = request.user.username
        print(un)
        member = User.objects.get(username=un)
        uid = member.id
        print(uid)
        bookappointment = BookAppointment.objects.get(user_id=uid)
        bookappointment.delete()
        logout(request)
        return redirect('home')
    return redirect('home')


@login_required
def createtodo(request):
    if request.method == 'GET':
        return render(request, 'todo/createtodo.html', {'form': TodoForm()})
    else:
        try:
            form = TodoForm(request.POST)
            newtodo = form.save(commit=False)
            newtodo.user = request.user
            newtodo.save()
            return redirect('currenttodos')
        except ValueError:
            return render(request, 'todo/createtodo.html',
                          {'form': TodoForm(), 'error': 'Bad data passed in. Try again.'})


@login_required
def currenttodos(request):
    if request.method == 'GET':
        try:
            un = request.user.username
            print(un)
            otp = request.GET['otp']
            print(otp, "from request")
            member = User.objects.get(username=un)
            user_id = member.id
            appointment = BookAppointment.objects.get(user_id=user_id)
            app_token = appointment.id
            if (str(app_token) == str(otp)):
                print('Token  MATCHED')
                # return redirect('currenttodos')
                return redirect('completedtodos')
                # return render(request, 'todo/viewtodo.html')
                # viewtodo()

            else:
                print("ENTERED WRONG Token")
                return render(request, 'todo/currenttodos.html',
                              {'error': 'Wrong Token Entered Please check the Mail for appointment Details'})
        except:
            pass
    return render(request, 'todo/currenttodos.html')


@login_required
def bookappointment(request, date):
    print('SNIST')
    print(request.user.username)
    FR = face_id(request.user.username)
    if FR == 0:
        logout(request)
        return redirect('home')
    user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
    login(request, user)
    phone_num = request.user.email
    print(phone_num)

    EMAIL.send_mail("You have booked an appointment at : " + str(date) + " Please log in at this time.", phone_num,
                    True)
    return render(request, 'todo/bookappointment.html')


@login_required
def completedtodos(request):
    print('SNIST')
    print(request.user.username)
    FR = face_id(request.user.username)
    if FR == 0:
        logout(request)
        return redirect('home')
    un = request.user.username
    member = User.objects.get(username=un)
    email = member.email
    # try:
    #     app_tok_details = BookAppointment.objects.get(user_id=member.id)
    # except BookAppointment.DoesNotExist:
    #     app_tok_details = None
    # if not app_tok_details:
    #     app_date = app_tok_details.appointment_date
    #     app_token = app_tok_details.id
    #     print(email)
    #     EMAIL.send_mail(
    #         "You have booked an appointment at : " + str(app_date) + " Please log in at this time.",
    #         email, app_token, True)
    #     print("email sent for appointment confirmation")
    #         # email=User.objects.get(e)
    #     return render(request, 'todo/bookappointment.html')
    return render(request, 'todo/completedtodos.html')


@login_required
def viewtodo(request):
    print('SNIST')
    return render(request, 'todo/viewtodo.html')

    # todo = get_object_or_404(Todo, pk=todo_pk, user=request.user)
    # if request.method == 'GET':
    #     form = TodoForm(instance=todo)
    #     return render(request, 'todo/viewtodo.html', {'todo':todo, 'form':form})
    # else:
    #     try:
    #         form = TodoForm(request.POST, instance=todo)
    #         form.save()
    #         return redirect('currenttodos')
    #     except ValueError:
    #         return render(request, 'todo/viewtodo.html', {'todo':todo, 'form':form, 'error':'Bad info'})


@login_required
def completetodo(request):
    print('SNIST')
    # todo = get_object_or_404(Todo, pk=todo_pk, user=request.user)
    # if request.method == 'POST':
    #     todo.datecompleted = timezone.now()
    #     todo.save()
    return redirect('completedtodos')


@login_required
def deletetodo(request, todo_pk):
    todo = get_object_or_404(Todo, pk=todo_pk, user=request.user)
    if request.method == 'POST':
        todo.delete()
        return redirect('currenttodos')
