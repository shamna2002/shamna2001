from django.forms import ValidationError
from django.shortcuts import render,redirect
from .import models
from .models import Agency, Job, JobApplication, OnlineClass, studentreg
from django.contrib import messages
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import fitz  # PyMuPDF for PDF parsing
import random
import requests  # Added for API calls

import os
import openai

# Import GROQ settings
GROQ_API_KEY = getattr(settings, 'GROQ_API_KEY', '')
GROQ_API_URL = getattr(settings, 'GROQ_API_URL', 'https://api.groq.com/openai/v1/chat/completions')
GROQ_MODEL = getattr(settings, 'GROQ_MODEL', 'llama3-8b-8192')

# Make spacy import optional to avoid DLL issues
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except (ImportError, OSError) as e:
    print(f"Spacy not available: {e}")
    nlp = None
    SPACY_AVAILABLE = False

# Function to extract text from PDF
def extract_text_from_pdf(pdf_path):
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text()
            print("extracted text: ", text)
    return text

def extract_entities(text):
    if not SPACY_AVAILABLE or nlp is None:
        print("Spacy not available, using basic text analysis")
        # Basic fallback - extract common keywords
        common_skills = ['python', 'java', 'javascript', 'html', 'css', 'sql', 'react', 'django', 'flask', 'node', 'angular', 'vue', 'git', 'docker', 'kubernetes', 'aws', 'azure', 'machine learning', 'data science', 'artificial intelligence']
        skills = []
        text_lower = text.lower()
        for skill in common_skills:
            if skill in text_lower:
                skills.append(skill)
        return set(skills)
    
    doc = nlp(text)
    skills = []
    for ent in doc.ents:
        # Filter for relevant entities, e.g., skills, qualifications
        if ent.label_ in ("ORG", "PERSON", "GPE", "NORP", "SKILL", "WORK_OF_ART", "MISC",
                          "DATE", "TIME", "MONEY", "QUANTITY", "PERCENT", "LANGUAGE", 
                          "PRODUCT", "EVENT", "FAC", "DEGREE",):
            skills.append(ent.text.lower())
    return set(skills)
# Create your views here.
  
def home(request):
    return render(request,'home.html')
def index(request):
    return render(request,'index.html')

def tindex(request):
    return render(request,'tindex.html')

def admin_panel(request):
    return render(request,'admin_panel.html')




def profile(request):
    e = request.session.get('email')  
    if not e:
        alert = "<script>alert('Need to Login');window.location.href='/student_login/';</script>"
        return HttpResponse(alert)

    else:
    
        if 'email' in request.session:
            email=request.session['email']
            try:
                user=models.studentreg.objects.get(email=email)
                user.password_suffix = user.password[-2:]  
            except :
                return redirect('studentreg')
    return render(request, 'profile.html', {'u':user})

def editprofile(request):
     if 'email' in request.session:
        email=request.session['email']
        user=models.studentreg.objects.get(email=email)
        resumedtls=Resumes.objects.get(jobseeker=user)
        if request.method=='POST':
            name=request.POST.get('name')
            regno=request.POST.get('register_no')
            address=request.POST.get('address')
            gender=request.POST.get('gender')
            course=request.POST.get('course')
            sem=request.POST.get('SEM')
            dob=request.POST.get('birth_date')
            phone=request.POST.get('phno')
            email=request.POST.get('email')
            password=request.POST.get('pass')
            profilepic=request.FILES.get('profilepic')
            user.name=name
            user.regno=regno
            user.add=address
            user.gender=gender
            user.course=course
            user.sem=sem
            user.dob=dob
            user.phno=phone
            user.password=password
            if profilepic:
                user.profilepic=profilepic
            user.save()
            return redirect('profile')
        else:
            
            return render (request,'editprofile.html',{'user':user})
        
        
def delprofile(request):
   if 'email' in request.session:
        email=request.session['email']
        user=models.studentreg.objects.get(email=email)
        user.delete()
        return redirect('index')
    
def logout(request):
    request.session.flush()
    
    return redirect('/')
    
    
# def teacherreg(request):
#     if request.method=='POST':
#         name=request.POST.get('name')
#         gender=request.POST.get('gender')
#         dep=request.POST.get('department')
#         course=request.POST.get('course')
#         phone=request.POST.get('phno')
#         email=request.POST.get('email')
#         password=request.POST.get('pass')
#         profilepic=request.FILES.get('profilepic')
#         try:
#             reg=models.staffreg.objects.get(email=email)
#             if reg:
#                 msg='Email already exists!'
#                 return render(request,'teacherreg.html',{'msg':msg})
#         except :
#             obj=models.staffreg(name=name,gender=gender,department=dep,course=course,phno=phone,email=email,password=password,profilepic=profilepic)
#             obj.save()
#             return redirect('tlogin')
        
        
#     return render(request,'teacherreg.html')

def tlogin(request):
    if request.method=='POST':
        email=request.POST.get('email')
        password=request.POST.get('pass')
        try:
            us=models.staffreg.objects.get(email=email,password=password)
            semail=us.email
            request.session['email']=semail
            return redirect('tindex')
        except:
            msg="invalid username"
            return render(request,'tlogin.html',{'msg':msg})
    return render (request,'tlogin.html')

 
def tprofile(request):
    if 'email' in request.session:
        email=request.session['email']
        try:
            user=models.staffreg.objects.get(email=email)
            user.password_suffix = user.password[-2:]  
        except :
            return redirect('teacherreg')
    return render(request, 'tprofile.html', {'u':user})

def tlogout(request):
     if 'email' in request.session:
        email=request.session['email']
        try:
            user=models.staffreg.objects.get(email=email)
        except:
            return  redirect('tlogin') 
        request.session.flush()
        return redirect('home')
    
    
    
def teditprofile(request):
     if 'email' in request.session:
        email=request.session['email']
        user=models.staffreg.objects.get(email=email)
        if request.method=='POST':
           name=request.POST.get('name')
           gender=request.POST.get('gender')
           department=request.POST.get('department')
           course=request.POST.get('course')
           phone=request.POST.get('phno')
           email=request.POST.get('email')
           password=request.POST.get('pass')
           profilepic=request.FILES.get('profilepic')
           user.name=name
           user.department=department
           user.gender=gender
           user.course=course
           user.phno=phone
           user.password=password
           if profilepic:
                user.profilepic=profilepic
           user.save()
           return redirect('tprofile')
        else:
            
            return render (request,'teditprofile.html',{'user':user})
        
        
def tdelprofile(request):
   if 'email' in request.session:
        email=request.session['email']
        user=models.staffreg.objects.get(email=email)
        user.delete()
        return redirect('home')
  
  
#admin section start
  
# def adminlogin(request):
#     if request.method=='POST':
#         username=request.POST.get('username')
#         password=request.POST.get('pass')
#         try:
#             us=models.adminreg.objects.get(name=username,password=password)
#             username=us.name
#             request.session['username']=username
#             return redirect('adminindex')
#         except Exception as e:
#             print(e)
#             msg="invalid username"
#             return render(request,'adminlogin.html',{'msg':msg})
#     return render (request,'adminlogin.html') 


#admin staff details verification 
def adminstaffview(request):
    staff=staffreg.objects.all()
    return render(request,'adminstaffview.html',{'staff': staff})

def update_verify_no(request, staff_id):
    staff = get_object_or_404(staffreg, id=staff_id)
    
    if request.method == 'POST':
        verify_no = request.POST.get('verify_no')
        staff.verify_no = verify_no
        staff.save()
        alert="<script>alert('Verification code Created Successfully');window.location.href='/admin_panel/';</script>"
        return HttpResponse(alert)  # Redirect to the staff view after updating

    return HttpResponse("Invalid request", status=400)



def adprofile(request):
    if 'username' in request.session:
        username=request.session['username']
        try:
            user=models.studentreg.objects.all()
            return render(request, 'adprofile.html', {'u':user})
        except :
            return redirect('adminlogin')
    return redirect('adminlogin')
   
def editadprofile(request,sid):
    if 'username' in request.session:
        user=models.studentreg.objects.get(id=sid)
        if request.method=='POST':
            name=request.POST.get('name')
            regno=request.POST.get('register_no')
            address=request.POST.get('address')
            gender=request.POST.get('gender')
            course=request.POST.get('course')
            sem=request.POST.get('SEM')
            dob=request.POST.get('birth_date')
            phone=request.POST.get('phno')
            email=request.POST.get('email')
            password=request.POST.get('pass')
            profilepic=request.FILES.get('profilepic')
            user.name=name
            user.regno=regno
            user.add=address
            user.gender=gender
            user.course=course
            user.sem=sem
            user.dob=dob
            user.phno=phone
            user.password=password
            if profilepic:
                user.profilepic=profilepic
            user.save()
            return redirect('adprofile')
        else:
            user=models.studentreg.objects.get(id=sid)
            return render (request,'editadprofile.html',{'user':user})
    else:
        return redirect('adminlogin')
    
    
def deladprofile(request,sid):
   if 'username' in request.session:
        user=models.studentreg.objects.get(id=sid)
        user.delete()
        return redirect('adprofile')
    

def stafflist(request):
    if 'username' in request.session:
        username=request.session['username']
        try:
            user=models.staffreg.objects.all()
            return render(request, 'stafflist.html', {'u':user})
        except :
            return redirect('adminlogin')
    return redirect('adminlogin')
   
def edittrprofile(request,tid):
     if 'username' in request.session:
        user=models.staffreg.objects.get(id=tid)
        if request.method=='POST':
           name=request.POST.get('name')
           gender=request.POST.get('gender')
           department=request.POST.get('department')
           course=request.POST.get('course')
           phone=request.POST.get('phno')
           email=request.POST.get('email')
           password=request.POST.get('pass')
           profilepic=request.FILES.get('profilepic')
           user.name=name
           user.email=email
           user.department=department
           user.gender=gender
           user.course=course
           user.phno=phone
           user.password=password
           if profilepic:
                user.profilepic=profilepic
           user.save()
           return redirect('teacherlist')
       
        else:
            user=models.staffreg.objects.get(id=tid)
            return render (request,'edittrprofile.html',{'user':user})
     else:   
        return redirect('teacherlist')
    
    
    
def deltrprofile(request,tid):
   if 'username' in request.session:
        user=models.staffreg.objects.get(id=tid)
        user.delete()
        return redirect('teacherlist')
    
    

    
def addteacherreg(request):
    if request.method=='POST':
        name=request.POST.get('name')
        gender=request.POST.get('gender')
        dep=request.POST.get('department')
        course=request.POST.get('course')
        phone=request.POST.get('phno')
        email=request.POST.get('email')
        password=request.POST.get('pass')
        profilepic=request.FILES.get('profilepic')
        try:
            reg=models.staffreg.objects.get(email=email)
            if reg:
                msg='Email already exists!'
                return render(request,'teacherreg.html',{'msg':msg})
        except :
            obj=models.staffreg(name=name,gender=gender,department=dep,course=course,phno=phone,email=email,password=password,profilepic=profilepic)
            obj.save()
            return redirect('teacherlist')
        
        
    return render(request,'addteacherreg.html')


def addstudentreg(request):
    if request.method=='POST':
        name=request.POST.get('name')
        regno=request.POST.get('register_no')
        address=request.POST.get('address')
        gender=request.POST.get('gender')
        course=request.POST.get('course')
        sem=request.POST.get('SEM')
        dob=request.POST.get('birth_date')
        phone=request.POST.get('phno')
        email=request.POST.get('email')
        password=request.POST.get('pass')
        profilepic=request.FILES.get('profilepic')
        obj=models.studentreg(name=name,regno=regno,add=address,gender=gender,course=course,sem=sem,dob=dob,phno=phone,email=email,password=password,profilepic=profilepic)
        obj.save()
        return redirect('adprofile')
        
        
    return render(request,'addstudentreg.html')



def sfeedback(request):
    if 'email' in request.session:
        email=request.session['email']
        user=studentreg.objects.get(email=email)
        message = None
        if request.method == 'POST':
            feedback_text = request.POST.get('feedback')

        # Save the feedback to the database
            studentfeed.objects.create(student=user,feedback=feedback_text)

            message = "Thank you for your feedback!"

        return render(request, 'sfeedback.html', {'message': message})
    else:
        return redirect('index')
    
    

def feedback(request):
    if 'email' in request.session:
        email=request.session['email']
        user=staffreg.objects.get(email=email)
        message = None
        if request.method == 'POST':
            feedback_text = request.POST.get('feedback')

        # Save the feedback to the database
            stafffeed.objects.create(staff=user,feedback=feedback_text)

            message = "Thank you for your feedback!"

        return render(request, 'feedback.html', {'message': message})
    else:
        return redirect('index')
    
    
# for agency
def feedbackagency(request):
    if 'email' in request.session:
        email=request.session['email']
        user=Agency.objects.get(email=email)
        message = None
        if request.method == 'POST':
            feedback_text = request.POST.get('feedback')

        # Save the feedback to the database
            agencyfeed.objects.create(agency=user,feedback=feedback_text)

            message = "Thank you for your feedback!"

        return render(request, 'feedback_agency.html', {'message': message})
    else:
        return redirect('/agency_login/')


def feedbacklist(request):
    if 'username' in request.session:
        username=request.session['username']
        try:
            user=models.staffreg.objects.all()
            return render(request, 'teacherlist.html', {'u':user})
        except :
            return redirect('adminlogin')
    return redirect('adminlogin')



#Student Register
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import studentreg
from django.http import HttpResponse

def student_reg(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        regno = request.POST.get('regno')
        add = request.POST.get('add')
        gender = request.POST.get('gender')
        course = request.POST.get('course')
        sem = request.POST.get('sem')
        dob = request.POST.get('dob')
        phno = request.POST.get('phno')
        email = request.POST.get('email')
        password = request.POST.get('password')
        profilepic = request.FILES.get('profilepic')

        if studentreg.objects.filter(email=email).exists():
            alert_message = "<script>alert('This email is already existing ');window.location.href='/student_reg/';</script>"
            return HttpResponse(alert_message)

        student = studentreg(
            name=name, regno=regno, add=add, gender=gender,
            course=course, sem=sem, dob=dob, phno=phno,
            email=email, password=password, profilepic=profilepic
        )
        student.save()
        alert_message = "<script>alert('Your Registration is successfully completed ');window.location.href='/student_login/';</script>"
        return HttpResponse(alert_message)

    return render(request, 'student_reg.html')




def student_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            # Try to get the user from the database
            user = studentreg.objects.get(email=email, password=password)
            request.session['email'] = user.email
            alert_message = "<script>alert('Successfully logined ');window.location.href='/index/';</script>"
            return HttpResponse(alert_message)
            
        except studentreg.DoesNotExist:
            # If the user is not found or password is incorrect, return an error message
            msg = "Invalid email or password"
            return render(request, 'student_login.html', {'msg': msg})
    
    # Render the login page if the request method is not POST
    return render(request, 'student_login.html')


def student_profile(request):
    e = request.session.get('email')  
    
    if not e:
        alert = "<script>alert('Need to Login');window.location.href='/student_login/';</script>"
        return HttpResponse(alert)
    else:
        email=request.session['email']
        cr = studentreg.objects.get(email=email)
        if cr:
            user_info = {
                'name':cr.name,
                'email':cr.email,
                'profilepic':cr.profilepic,
                'course':cr.course,
                'sem':cr.sem
                
                
            }
            return render(request,'student_profile.html',user_info)
        else:
            return render(request,'student_profile.html')
    
def student_update(request):
    email=request.session['email']
    cr = studentreg.objects.get(email=email)
    if cr:
        user_info = {
            'name':cr.name,
            'regno':cr.regno,
            'add':cr.add,
            'gender':cr.gender,
            'course':cr.course,
            'sem':cr.sem,
            'dob':cr.dob,
            'phno':cr.phno,
            'email':cr.email,
            'password':cr.password,
            'profilepic':cr.profilepic,
            
            
        }
        return render(request,'student_update.html',user_info)
    else:
        return render(request,'student_update.html')
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render
from .models import studentreg
from django.contrib import messages

def student_forget_password(request):
    if request.method=="POST":
        email=request.POST.get('email')
        
        try:
            user = studentreg.objects.get(email=email)
            password = user.password  # Retrieve the password (you may want to handle this differently in practice)

            # Send the password to the user via email
            subject = 'Your Password Reset Request'
            message = f'Hello {user.name},\n\nYour password is: {password}\n\nIf you did not request this, please reset your password.'
            from_email = settings.DEFAULT_FROM_EMAIL  # You need to configure this in your settings

            # Send the email
            send_mail(subject, message, from_email, [email])

            # Display a success message
            messages.success(request, "An email with your password has been sent.")

        except studentreg.DoesNotExist:
            # Handle the case where the email doesn't exist in the database
            messages.error(request, "Email address not found. Please try again.")
        
    return render(request, 'studentforget.html')

def staff_forget_password(request):
    if request.method=="POST":
        email=request.POST.get('email')
        
        try:
            user = staffreg.objects.get(email=email)
            password = user.password  # Retrieve the password (you may want to handle this differently in practice)

            # Send the password to the user via email
            subject = 'Your Password Reset Request'
            message = f'Hello {user.name},\n\nYour password is: {password}\n\nIf you did not request this, please reset your password.'
            from_email = settings.DEFAULT_FROM_EMAIL  # You need to configure this in your settings

            # Send the email
            send_mail(subject, message, from_email, [email])

            # Display a success message
            messages.success(request, "An email with your password has been sent.")

        except staffreg.DoesNotExist:
            # Handle the case where the email doesn't exist in the database
            messages.error(request, "Email address not found. Please try again.")
        
    return render(request, 'staffforgot.html')



from django.utils import timezone

def proupdate(request):
    
    email = request.session.get('email')

    if not email:
        return redirect('student_login') 
    if request.method == "POST":
        user = studentreg.objects.get(email=email)
        
        
        name = request.POST.get('name')
        regno = request.POST.get('regno')
        add = request.POST.get('add')
        gender = request.POST.get('gender')
        course = request.POST.get('course')
        sem = request.POST.get('sem')
        dob = request.POST.get('dob')
        phno = request.POST.get('phno')
        email = request.POST.get('email')
        password = request.POST.get('password')
        profilepic = request.FILES.get('profilepic') 

       
        user.name = name
        user.regno = regno
        user.add = add
        user.gender = gender
        user.course = course
        user.sem = sem
        user.dob = dob
        user.phno=phno
        user.email = email
        user.password = password
                
        
        if profilepic:
            user.profilepic = profilepic
        

        
        user.save()
        
        
        user_info = {
            'name':user.name,
            'regno':user.regno,
            'add':user.add,
            'gender':user.gender,
            'course':user.course,
            'sem':user.sem,
            'dob':user.dob,
            'phno':user.phno,
            'email':user.email,
            'password':user.password,
            'profilepic':user.profilepic,
            
            
        }
        
        return render(request, 'index.html', user_info)
    else:
        
        user = studentreg.objects.get(email=email)
       
        return render(request, 'student_update.html', {
            'name':user.name,
            'regno':user.regno,
            'add':user.add,
            'gender':user.gender,
            'course':user.course,
            'sem':user.sem,
            'dob':user.dob,
            'phno':user.phno,
            'email':user.email,
            'password':user.password,
            'profilepic':user.profilepic, 
        })
    
#staff registration
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import staffreg

def staff_reg(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        gender = request.POST.get('gender')
        department = request.POST.get('department')
        course = request.POST.get('course')
        phno = request.POST.get('phno')
        email = request.POST.get('email')
        password = request.POST.get('password')
        profilepic = request.FILES.get('profilepic')

        # Check if the email is already registered
        if staffreg.objects.filter(email=email).exists():
            alert_message = "<script>alert('Email is already existing ');window.location.href='/staff_reg/';</script>"
            return HttpResponse(alert_message)

        # Create and save the staff object
        staff = staffreg(
            name=name,
            gender=gender,
            department=department,
          
            phno=phno,
            email=email,
            password=password,
            profilepic=profilepic
        )
        staff.save()

        alert_message = "<script>alert('Your registration is successfully completed! ');window.location.href='/staff_login/';</script>"
        return HttpResponse(alert_message)
    
    return render(request, 'staff_reg.html')


def staff_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        verify=request.POST.get('verification')
        
        try:
            # Try to get the user from the database
            user = staffreg.objects.get(email=email, password=password, verify_no=verify)
            request.session['email'] = user.email
            alert_message = "<script>alert('Successfully logined ');window.location.href='/tindex/';</script>"
            return HttpResponse(alert_message)
            
        except staffreg.DoesNotExist:
            # If the user is not found or password is incorrect, return an error message
            msg = "Invalid email or password or verification code "
            return render(request, 'staff_login.html', {'msg': msg})
    
    # Render the login page if the request method is not POST
    return render(request, 'staff_login.html')


def staff_profile(request):
    email=request.session['email']
    cr = staffreg.objects.get(email=email)
    if cr:
        user_info = {
            'name':cr.name,
            'email':cr.email,
            'profilepic':cr.profilepic,
            
            'department':cr.department
            
            
        }
        return render(request,'staff_profile.html',user_info)
    else:
        return render(request,'staff_profile.html')
    
def staff_update(request):
    email=request.session['email']
    cr = staffreg.objects.get(email=email)
    if cr:
        user_info = {
            'name':cr.name,
            'gender':cr.gender,
            'department':cr.department,
            'phno':cr.phno,
            'email':cr.email,
            'password':cr.password,
            'profilepic':cr.profilepic,
            
            
        }
        return render(request,'staff_update.html',user_info)
    else:
        return render(request,'staff_update.html')



from django.utils import timezone

def staff_proupdate(request):
    
    email = request.session.get('email')

    if not email:
        return redirect('staff_login')  

    if request.method == "POST":
        user = staffreg.objects.get(email=email)
        
        
        name = request.POST.get('name')
        gender = request.POST.get('gender')
        department = request.POST.get('department')
       
        phno = request.POST.get('phno')
        email = request.POST.get('email')
        password = request.POST.get('password')
        profilepic = request.FILES.get('profilepic') 

       
        user.name = name
        user.department= department
        user.gender = gender
       
        
        user.phno=phno
        user.email = email
        user.password = password
                
        
        if profilepic:
            user.profilepic = profilepic
        

        
        user.save()
        
        
        user_info = {
            'name':user.name,
            'department':user.department,
            'gender':user.gender,
           
            'phno':user.phno,
            'email':user.email,
            'password':user.password,
            'profilepic':user.profilepic,
            
            
        }
        
        alert_message = "<script>alert('Your updations are successfully completed! ');window.location.href='/tindex/';</script>"
        return HttpResponse(alert_message)
    else:
        
        user = staffreg.objects.get(email=email)
       
        return render(request, 'staff_update.html', {
            'name':user.name,
            'department':user.department,
            'gender':user.gender,
            
            
            'phno':user.phno,
            'email':user.email,
            'password':user.password,
            'profilepic':user.profilepic, 
        })
    

#admin login
def admin_login(request):
   if request.method=="POST":
      uname=request.POST.get('username')
      psword=request.POST.get('password')
      u='admin'
      p='admin'
      if uname==u:
         if psword==p:
            alert_message = "<script>alert('Login Successfully ');window.location.href='/admin_panel/';</script>"
            return HttpResponse(alert_message)
            
   return render(request,'admin_login.html')

from django.shortcuts import render, get_object_or_404, redirect
from .models import staffreg

def staff_list(request):
    """View to list all staffs."""
    staffs = staffreg.objects.all().order_by('-id')
    return render(request, 'staff_list.html', {'staffs': staffs})

def delete_staff(request, id):
    """View to delete a staff by ID."""
    staff = get_object_or_404(staffreg, id=id)
    staff.delete()
    alert_message = "<script>alert('Deleted Successfully ');window.location.href='/staffs/';</script>"
    return HttpResponse(alert_message)


from django.shortcuts import render, get_object_or_404, redirect
from .models import studentreg

def student_list(request):
    """View to list all students."""
    students = studentreg.objects.all().order_by('-id')
    return render(request, 'student_list.html', {'students': students})

def delete_student(request, id):
    """View to delete a student by ID."""
    student = get_object_or_404(studentreg, id=id)
    student.delete()
    alert_message = "<script>alert('Deleted Successfully ');window.location.href='/students/';</script>"
    return HttpResponse(alert_message)





from .models import Note
from django.http import HttpResponse

def note_form(request):
    email = request.session.get('email')
    if not email:
        return redirect('staff_login')  # Redirect to login if no email in session

    try:
        staff = staffreg.objects.get(email=email)
    except staffreg.DoesNotExist:
        return redirect('tindex')
    
    if request.method == 'POST':
        # Retrieve data from the request
        title = request.POST.get('title')
        content = request.POST.get('content')
        file = request.FILES.get('file')

        if title and content:
            # Create a new note
            note = Note.objects.create(
                title=title,
                content=content,
                staff=staff,
                file=file
            )
            note.save()

            alert_message = "<script>alert('Notes uploaded successfully  ');window.location.href='/tindex/';</script>"
            return HttpResponse(alert_message)
        else:
            return HttpResponse("Title and content are required.", status=400)

    return render(request, 'note_form.html')



def online_class_form(request):
    email = request.session.get('email')
    if not email:
        return redirect('staff_login')  # Redirect to login if no email in session

    try:
        staff = staffreg.objects.get(email=email)
    except staffreg.DoesNotExist:
        return redirect('tindex')
    if request.method == 'POST':
        
        title = request.POST.get('title')
        description = request.POST.get('description')
        video_file = request.FILES.get('video_file')
        links = request.POST.get('links')

        if title and description:
            # Create a new online class
            online_class = OnlineClass.objects.create(
                title=title,
                description=description,
                staff=staff,
                video_file=video_file,
                links=links
            )
            online_class.save()

            alert_message = "<script>alert('Upload Video classes successfully ');window.location.href='/tindex/';</script>"
            return HttpResponse(alert_message)
        else:
            return HttpResponse("Title and description are required.", status=400)

    return render(request, 'online_class_form.html')

def notes_list(request):
    notes = Note.objects.all().order_by('-id') # Fetch all notes
    return render(request, 'notes_list.html', {'notes': notes})

def note_delete(request, note_id):
    
    note = get_object_or_404(Note, id=note_id)
    note.delete()
    alert_message = "<script>alert('Deleted Successfully ');window.location.href='/admin_panel/';</script>"
    return HttpResponse(alert_message)

# def note_delete(request, note_id):
#     note = Note.objects.get(id=note_id)
#     if request.method == 'POST':
#         note.delete()  # Delete the note
#         alert_message = "<script>alert('Deleted Successfully! ');window.location.href='/admin_panel/';</script>"
#         return HttpResponse(alert_message)
#     return render(request, 'notes_list.html', {'note': note})

def online_class_list(request):
    classes = OnlineClass.objects.all()
    return render(request, 'online_class_list.html', {'classes': classes})

def online_class_list_student(request):
    classes = OnlineClass.objects.all()
    return render(request, 'online_class_list_student.html', {'classes': classes})

from django.shortcuts import render
from .models import Note

def student_notelist(request):
    notes = Note.objects.select_related('staff').order_by('-created_at')
    return render(request, 'student_notelist.html', {'notes': notes})





def online_class_delete(request, pk):
    
    online_class = get_object_or_404(OnlineClass, id=pk)
    online_class.delete()
    alert_message = "<script>alert('Deleted Successfully ');window.location.href='/admin_panel/';</script>"
    return HttpResponse(alert_message)

def agency_list(request):
    agencies = Agency.objects.all().order_by('-id') # Retrieve all agencies
    return render(request, 'agency_list.html', {'agencies': agencies})

def delete_agency(request, agency_id):
    agency = get_object_or_404(Agency, id=agency_id)
    agency.delete()
    alert_message = "<script>alert('Deleted Successfully'); window.location.href='/agency_list/';</script>"
    return HttpResponse(alert_message)


from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_date
from datetime import date
import re
def agency_reg(request):
    if request.method == "POST":
        # Extract data from the POST request
        full_name = request.POST.get('full_name')
        email = request.POST.get('email').lower()  # Normalize email
        password = request.POST.get('password')
        birth_date = request.POST.get('birth_date')
        address = request.POST.get('address')
        proof = request.POST.get('proof')
        phone_number = request.POST.get('phone_number')
        gender = request.POST.get('gender')
        profile_pic = request.FILES.get('profile_pic')  # Handle file upload

        # Basic validation for required fields
        if not full_name or not email or not password or not birth_date:
            messages.error(request, "Full name, email, password, and birth date are required fields.")
            return render(request, 'agency_reg.html')

        # Validate email uniqueness
        if Agency.objects.filter(email=email).exists():
            alert_message = "<script>alert('This email is already registered. Please choose a different email.');window.location.href='/agency_reg/';</script>"
            return HttpResponse(alert_message)
           
        # Validate phone number
        if not re.match(r'^\d{10}$', phone_number):
            messages.error(request, "Please enter a valid 10-digit phone number.")
            return render(request, 'agency_reg.html')

        # Validate birth date
        birth_date_parsed = parse_date(birth_date)
        if not birth_date_parsed:
            messages.error(request, "Please enter a valid birth date.")
            return render(request, 'agency_reg.html')

        today = date.today()
        age = today.year - birth_date_parsed.year - ((today.month, today.day) < (birth_date_parsed.month, birth_date_parsed.day))
        if age < 18:
            messages.error(request, "You must be at least 18 years old to register.")
            return render(request, 'agency_reg.html')

        if birth_date_parsed > today:
            messages.error(request, "Birth date cannot be in the future.")
            return render(request, 'agency_reg.html')

        # Create and save the agency object
        try:
            agency = Agency(
                full_name=full_name,
                email=email,
                password=password,
                birth_date=birth_date,
                address=address,
                proof=proof,
                phone_number=phone_number,
                gender=gender,
                profile_pic=profile_pic  # Store the uploaded file
            )
            agency.save()
            alert_message = "<script>alert('Agency registered successfully.');window.location.href='/agency_login/';</script>"
            return HttpResponse(alert_message)
            
        except ValidationError as e:
            messages.error(request, f"Error: {e.message}")
            return render(request, 'agency_reg.html')

    return render(request, 'agency_reg.html')

def agency_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        try:
            # Try to find the user based on the email and password
            us = Agency.objects.get(email=email, password=password)
            
            # Store the email in the session
            request.session['email'] = us.email
            alert_message = "<script>alert('Login success ');window.location.href='/agency_home/';</script>"
            return HttpResponse(alert_message)
            
        except Agency.DoesNotExist:
            # If no matching user is found, set error message
            mm = "Invalid email or password"
            return render(request, 'agency_login.html', {'mm': mm})
    
    # If the request is a GET request, just render the login page
    return render(request, 'agency_login.html')

def agency_home(request):
    return render(request, 'agency_home.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Agency

def agency_profile(request):
    # Fetching the user from the session
    email = request.session.get('email')
    
    if email:
        try:
            # Fetch the user profile
            cr = Agency.objects.get(email=email)
        except Agency.DoesNotExist:
            cr = None
        
        # If the profile exists, process the update logic
        if cr:
            if request.method == 'POST':
                # Capture data from form, but ensure sensitive data like email and password are handled correctly
                full_name = request.POST.get('full_name', cr.full_name)
                email = request.POST.get('email', cr.email)  # Keep the email the same as it's readonly
                password = request.POST.get('password', cr.password)
                birth_date = request.POST.get('birth_date', cr.birth_date)
                address = request.POST.get('address', cr.address)
                proof = request.POST.get('proof', cr.proof)
                phone_number = request.POST.get('phone_number', cr.phone_number)
                gender = request.POST.get('gender', cr.gender)

                # Only update password if a new one is provided
                if password and password != cr.password:
                    cr.password = password  # Hash the password before saving

                # Update the other fields
                cr.full_name = full_name
                cr.email = email  # Email remains unchanged
                cr.birth_date = birth_date
                cr.address = address
                cr.proof = proof
                cr.phone_number = phone_number
                cr.gender = gender
                
                # Handle profile pic upload
                profile_pic = request.FILES.get('profile_pic')
                if profile_pic:
                    cr.profile_pic = profile_pic

                # Save the updated profile
                cr.save()
                alert_message = "<script>alert('Profile updated successfully! ');window.location.href='/agency_profile/';</script>"
                return HttpResponse(alert_message)
                
            # If not POST, render the profile page with current user data
            user_info = {
                'full_name': cr.full_name,
                'email': cr.email,
                'password': cr.password,  # Consider not sending password here for security
                'birth_date': cr.birth_date,
                'address': cr.address,
                'proof': cr.proof,
                'phone_number': cr.phone_number,
                'gender': cr.gender,
                'profile_pic': cr.profile_pic,
            }
            return render(request, 'agency_profile.html', user_info)
        else:
            # If user doesn't exist, you can redirect or handle the case as needed
            messages.error(request, 'User profile not found.')
            return redirect('agency_home')  # Adjust to your home or login page
    else:
        # If session email doesn't exist, redirect or return appropriate message
        messages.error(request, 'Please login first.')
        return redirect('agency_login')  # Adjust if necessary


def post_job(request):
    email = request.session.get('email')
    if not email:
        return redirect('agency_login')  # Redirect to login if no email in session

    try:
        agency = Agency.objects.get(email=email)
    except Agency.DoesNotExist:
        return redirect('agency_home')  # Redirect if donor not found

    if request.method == 'POST':
        # Retrieve donation amount from form data
        title = request.POST.get('title')
        description = request.POST.get('description')
        location = request.POST.get('location')
        required_skills = request.POST.get('required_skills')
        contact_phone = request.POST.get('contact_phone')
        file = request.FILES.get('file')
        
        Job.objects.create(
            agency=agency,
            title=title,
            description=description,
            location=location,
            required_skills=required_skills,
            contact_phone=contact_phone,
            file=file
        )
        alert_message = "<script>alert('Post Job  success ');window.location.href='/agency_home/';</script>"
        return HttpResponse(alert_message)
    # If GET request, render the form with donor details
    user_info = {
        'full_name': agency.full_name,
        'email': agency.email,
        'phone_number': agency.phone_number,
        'address': agency.address,
    }
    return render(request, 'post_job.html', user_info)

def jobs(request):
    jobs = Job.objects.all()  # Assuming you have a Job model
    return render(request, 'jobs.html', {'jobs': jobs})

def apply_job(request, job_id):
    job = Job.objects.get(id=job_id)
    
    if request.method == 'POST':
        try:
            # Assuming the logged-in user's email corresponds to a worker's email
            email = request.session.get('email')
            student = studentreg.objects.get(email=email)
            
            # Check if the student has already applied for this job
            existing_application = JobApplication.objects.filter(job=job, student=student).exists()
            
            if existing_application:
                # Return an alert if the user has already applied
                return HttpResponse("<script>alert('You have already applied for this job.'); window.location.href='/index/';</script>", content_type="text/html")

            # Save the job application with the uploaded resume
            application = JobApplication(
                job=job,
                student=student,
                message=request.POST.get('message'),  # Optional message from user
                file=request.FILES.get('resume')  # Uploaded resume
            )
            application.save()
            
            alert_message = "<script>alert('Your application was successfully submitted!'); window.location.href='/index/';</script>"
            return HttpResponse(alert_message, content_type="text/html")
        
        except studentreg.DoesNotExist:
            return HttpResponse("You must be registered as a worker to apply for jobs.", status=400)
    
    return render(request, 'apply_job.html', {'job': job})


def jobapplicationlist(request):
    email = request.session.get('email')
    if email:
        # Find the agency based on the logged-in user's email
        agency = Agency.objects.filter(email=email).first()
        
        if agency:
            # Filter applications for jobs posted by this agency
            applications = JobApplication.objects.filter(job__agency=agency)
        else:
            applications = JobApplication.objects.none()  # No applications if agency is not found

        return render(request, 'jobapplicationlist.html', {'applications': applications})
    else:
        return redirect('agency_login')

def update_job_application_status(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        
        if new_status in dict(JobApplication.STATUS_CHOICES):
            application.status = new_status
            application.save()
            messages.success(request, f"Status updated to {application.get_status_display()}")
        else:
            messages.error(request, "Invalid status.")
        
        return redirect('jobapplicationlist')  # Redirect back to the list view
    
# from django.shortcuts import render, redirect
# from django.http import JsonResponse
# from .models import Quiz
# import openai

# # Set your OpenAI API key

# def generate_question(request):
#     if request.method == "POST":
#         print("vhghg")
#         topic = request.POST.get("topic", "general knowledge")
#         print('topic', topic)
#         prompt = f"Generate 10 unique multiple-choice questions about {topic}. Each question should have 4 options (A, B, C, D) and indicate the correct answer using the format 'Correct answer: <option>'. Separate each question with a blank line."
#         try:
#             response = openai.ChatCompletion.create(
#                 model="gpt-3.5-turbo",
#                 messages=[
#                     {"role": "system", "content": "You are a helpful assistant."},
#                     {"role": "user", "content": prompt},
#                 ],
#                 max_tokens=1000,
#             )
#             content = response["choices"][0]["message"]["content"].strip()
#             questions = content.split("\n\n")  # Separate questions by blank lines
            
#             for q in questions:
#                 lines = q.split("\n")
#                 question = lines[0].strip()
#                 options = [line.split(") ", 1)[-1].strip() for line in lines[1:5]]
#                 correct_option_text = next((line for line in lines if "Correct answer:" in line), None)
#                 correct_letter = correct_option_text.split(":")[-1].strip().upper()
#                 correct_option = {"A": 1, "B": 2, "C": 3, "D": 4}.get(correct_letter)

#                 if correct_option is None:
#                     continue  # Skip invalid questions

#                 Quiz.objects.create(
#                     question=question,
#                     option1=options[0],
#                     option2=options[1],
#                     option3=options[2],
#                     option4=options[3],
#                     correct_option=correct_option,
#                 )
#             return redirect("take_quiz")  # Redirect to the quiz page after saving
#         except Exception as e:
#             return render(request, "generate_question.html", {"error": str(e)})
#     return render(request, "generate_question.html")





# from .models import Quiz
# import openai

# # Set your OpenAI API key
import os
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

# # from openai import OpenAI  # Commented out - using older API style
# from django.shortcuts import render, redirect
# from .models import Quiz
# # New skill-based quiz system
# from .models import SkillMaterial, ExtractedSkill, SkillQuestion, SkillAnswer
# import tempfile
# import os

# def generate_question(request):
#     """Generate questions from resume or manual topic"""
    
#     # Add a simple API test
#     if request.GET.get('test'):
#         return test_groq_connection(request)
    
#     if request.method == "POST":
#         resume_file = request.FILES.get("resume")
#         manual_topic = request.POST.get("topic", "").strip()
#         action = request.POST.get("action", "")def view(request):
def view(request):
    action = request.POST.get("action")

    # RESET
    if action == "reset":
        request.session.pop('extracted_skills', None)
        return render(request, "generate_question.html")

    # SKILL QUIZ
    if action == "generate_skill_quiz":
        skill_topic = request.POST.get("skill_topic", "").strip()

        if skill_topic:
            return generate_quiz_from_topic(request, skill_topic)

        return render(request, "generate_question.html", {
            "error": "No skill selected for quiz generation.",
            "extracted_skills": request.session.get("extracted_skills", {})
        })

    # EXTRACTED SKILL QUIZ
    if action == "generate_quiz":
        extracted_skills = request.session.get('extracted_skills', {})

        if not extracted_skills:
            return render(request, "generate_question.html", {
                "error": "No skills found. Please upload a resume first."
            })

        all_skills = []
        all_skills.extend(extracted_skills.get('languages', []))
        all_skills.extend(extracted_skills.get('technical', []))
        all_skills.extend(extracted_skills.get('additional', []))

        if not all_skills:
            return render(request, "generate_question.html", {
                "error": "No usable skills found."
            })

        return render(request, "generate_question.html", {
            "skills": all_skills
        })

    return render(request, "generate_question.html")
    if action == "reset":
        request.session.pop('extracted_skills', None)
        return render(request, "generate_question.html")

    # Handle skill quiz generation
    if action == "generate_skill_quiz":
        skill_topic = request.POST.get("skill_topic", "").strip()

        if skill_topic:
            return generate_quiz_from_topic(request, skill_topic)

        return render(request, "generate_question.html", {
            "error": "No skill selected for quiz generation.",
            "extracted_skills": request.session.get("extracted_skills", {})
        })

    # Handle quiz generation from extracted skills
    if action == "generate_quiz":
        extracted_skills = request.session.get('extracted_skills', {})

        if not extracted_skills:
            return render(request, "generate_question.html", {
                "error": "No skills found. Please upload a resume first."
            })

        all_skills = []
        all_skills.extend(extracted_skills.get('languages', []))
        all_skills.extend(extracted_skills.get('technical', []))
        all_skills.extend(extracted_skills.get('additional', []))

        if not all_skills:
            return render(request, "generate_question.html", {
                "error": "No usable skills found."
            })

        # continue your quiz generation logic here

    return render(request, "generate_question.html")
        # Handle quiz generation from extracted skills
#         if action == "generate_quiz":
#             extracted_skills = request.session.get('extracted_skills', {})
#             if not extracted_skills:
#                 return render(request, "generate_question.html", {
#                     "error": "No skills found. Please upload a resume first."
#                 })
            
#             # Combine all skills for quiz generation
#             all_skills = []
#             all_skills.extend(extracted_skills.get('languages', []))
#             all_skills.extend(extracted_skills.get('technical', []))
#             all_skills.extend(extracted_skills.get('additional', []))
            
#             if not all_skills:
#                 return render(request, "generate_question.html", {
#                     "error": "No skills extracted from resume. Please try with a different resume.",
#                     "extracted_skills": extracted_skills
#                 })
            
#             # Create topic string from all skills
#             skills_topic = f"technical skills including: {', '.join(all_skills[:8])}"
#             return generate_quiz_from_topic(request, skills_topic, extracted_skills)
        
#         # Handle manual topic input
#         if manual_topic and not resume_file:
#             return generate_quiz_from_topic(request, manual_topic)
        
#         # Handle resume upload
#         if resume_file:
#             try:
#                 # Save the uploaded file temporarily
#                 with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
#                     for chunk in resume_file.chunks():
#                         temp_file.write(chunk)
#                     temp_file_path = temp_file.name
                
#                 # Extract text from resume
#                 resume_text = extract_text_from_pdf(temp_file_path)
#                 print(f"Extracted text length: {len(resume_text)}")
#                 print(f"First 200 chars: {resume_text[:200]}")
                
#                 # Clean up temp file
#                 os.unlink(temp_file_path)
                
#                 if not resume_text.strip():
#                     return render(request, "generate_question.html", {
#                         "error": "Could not extract text from the PDF. Please ensure the PDF contains readable text."
#                     })
                
#                 # Use GROQ API to extract skills
#                 skills_dict = extract_skills_from_text(resume_text)
                
#                 # If GROQ API fails, try fallback extraction
#                 if not skills_dict:
#                     print("GROQ API failed, trying fallback extraction...")
#                     skills_dict = extract_skills_fallback(resume_text)
                
#                 if not skills_dict:
#                     return render(request, "generate_question.html", {
#                         "error": "Failed to extract skills from resume. Please try again or enter skills manually."
#                     })
                
#                 # Store skills in session
#                 request.session['extracted_skills'] = skills_dict
                
#                 return render(request, "generate_question.html", {
#                     "extracted_skills": skills_dict
#                 })
                    
#             except Exception as e:
#                 return render(request, "generate_question.html", {
#                     "error": f"Error processing resume: {str(e)}"
#                 })
        
#         # If no resume file and no manual topic
#         return render(request, "generate_question.html", {
#             "error": "Please upload a resume file or enter a topic manually"
#         })

#     # GET request - check if we have extracted skills in session
#     extracted_skills = request.session.get('extracted_skills', {})
#     return render(request, "generate_question.html", {
#         "extracted_skills": extracted_skills if extracted_skills else None
#     })


# def test_groq_connection(request):
#     """Test GROQ API connection"""
#     try:
#         headers = {
#             "Authorization": f"Bearer {GROQ_API_KEY}",
#             "Content-Type": "application/json",
#         }
        
#         payload = {
#             "model": GROQ_MODEL,
#             "messages": [
#                 {"role": "user", "content": "Say hello in one word"},
#             ],
#             "temperature": 0.1,
#             "max_tokens": 10,
#         }
        
#         response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=10)
        
#         result = {
#             "status_code": response.status_code,
#             "response_text": response.text[:500],
#             "api_key_length": len(GROQ_API_KEY),
#             "model": GROQ_MODEL,
#             "url": GROQ_API_URL
#         }
        
#         return render(request, "generate_question.html", {
#             "error": f"API Test Result: {result}"
#         })
        
#     except Exception as e:
#         return render(request, "generate_question.html", {
#             "error": f"API Test Error: {str(e)}"
#         })


# def extract_skills_fallback(resume_text):
#     """Fallback skill extraction using keyword matching"""
#     try:
#         print("Using fallback skill extraction...")
        
#         # Convert to lowercase for matching
#         text_lower = resume_text.lower()
        
#         # Define skill keywords
#         programming_languages = [
#             'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift',
#             'kotlin', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'typescript', 'dart', 'perl'
#         ]
        
#         technical_skills = [
#             'react', 'angular', 'vue', 'django', 'flask', 'spring', 'node.js', 'express',
#             'mysql', 'postgresql', 'mongodb', 'redis', 'docker', 'kubernetes', 'aws', 'azure',
#             'git', 'jenkins', 'linux', 'windows', 'apache', 'nginx', 'tensorflow', 'pytorch',
#             'machine learning', 'data analysis', 'api', 'rest', 'graphql', 'microservices'
#         ]
        
#         additional_skills = [
#             'project management', 'agile', 'scrum', 'leadership', 'communication', 'teamwork',
#             'problem solving', 'analytical', 'creative', 'detail oriented', 'time management',
#             'critical thinking', 'collaboration', 'presentation', 'documentation', 'testing'
#         ]
        
#         # Extract skills found in text
#         found_languages = [skill for skill in programming_languages if skill in text_lower]
#         found_technical = [skill for skill in technical_skills if skill in text_lower]
#         found_additional = [skill for skill in additional_skills if skill in text_lower]
        
#         # Capitalize first letter of each skill
#         found_languages = [skill.title() for skill in found_languages]
#         found_technical = [skill.title() for skill in found_technical]
#         found_additional = [skill.title() for skill in found_additional]
        
#         skills_dict = {
#             'languages': found_languages[:10],  # Limit to 10 skills per category
#             'technical': found_technical[:10],
#             'additional': found_additional[:10]
#         }
        
#         print(f"Fallback extraction found: {skills_dict}")
        
#         # Check if we found any skills
#         total_skills = len(skills_dict['languages']) + len(skills_dict['technical']) + len(skills_dict['additional'])
#         if total_skills == 0:
#             # If no skills found, add some generic ones
#             skills_dict = {
#                 'languages': ['Python', 'JavaScript'],
#                 'technical': ['Web Development', 'Database Management'],
#                 'additional': ['Problem Solving', 'Communication']
#             }
#             print("No skills found, using generic skills")
        
#         return skills_dict
        
#     except Exception as e:
#         print(f"Error in fallback extraction: {str(e)}")
#         # Return basic skills as last resort
#         return {
#             'languages': ['Python', 'JavaScript'],
#             'technical': ['Web Development', 'Database Management'],
#             'additional': ['Problem Solving', 'Communication']
#         }


# def extract_skills_from_text(resume_text):
#     """Extract skills from resume text using GROQ API"""
#     try:
#         print(f"Starting skill extraction for text of length: {len(resume_text)}")
        
#         # Use GROQ API to extract skills by categories
#         skill_extraction_prompt = f"""
#         Analyze this resume text and extract skills in the following categories:

#         1. Programming Languages: (Python, Java, JavaScript, C++, etc.)
#         2. Technical Skills: (Frameworks, databases, tools, technologies like React, Django, MySQL, Docker, AWS, etc.)
#         3. Additional Skills: (Soft skills, domain knowledge, certifications, etc.)

#         Format your response EXACTLY like this:
#         PROGRAMMING_LANGUAGES: Python, Java, JavaScript
#         TECHNICAL_SKILLS: React, Django, MySQL, Docker, AWS
#         ADDITIONAL_SKILLS: Project Management, Machine Learning, Data Analysis

#         Resume text: {resume_text[:2000]}
#         """
        
#         print(f"GROQ API Key exists: {bool(GROQ_API_KEY)}")
#         print(f"GROQ API URL: {GROQ_API_URL}")
#         print(f"GROQ Model: {GROQ_MODEL}")
        
#         headers = {
#             "Authorization": f"Bearer {GROQ_API_KEY}",
#             "Content-Type": "application/json",
#         }
        
#         payload = {
#             "model": GROQ_MODEL,
#             "messages": [
#                 {"role": "system", "content": "You are a resume skill extraction expert. Extract skills in the exact format requested."},
#                 {"role": "user", "content": skill_extraction_prompt},
#             ],
#             "temperature": 0.2,
#             "max_tokens": 300,
#         }
        
#         print("Making GROQ API request...")
#         response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
        
#         print(f"GROQ API Response Status: {response.status_code}")
#         print(f"GROQ API Response Headers: {dict(response.headers)}")
        
#         if response.status_code != 200:
#             print(f"GROQ API Error Response: {response.text}")
#             return None
        
#         data = response.json()
#         print(f"GROQ API Response Data: {data}")
        
#         if "choices" in data and len(data["choices"]) > 0:
#             skills_text = data["choices"][0]["message"]["content"].strip()
#             print(f"GROQ Response Skills Text: {skills_text}")
            
#             # Parse the categorized skills
#             skills_dict = {
#                 'languages': [],
#                 'technical': [],
#                 'additional': []
#             }
            
#             for line in skills_text.split('\n'):
#                 line = line.strip()
#                 if line.startswith('PROGRAMMING_LANGUAGES:'):
#                     skills_dict['languages'] = [s.strip() for s in line.replace('PROGRAMMING_LANGUAGES:', '').split(',') if s.strip()]
#                 elif line.startswith('TECHNICAL_SKILLS:'):
#                     skills_dict['technical'] = [s.strip() for s in line.replace('TECHNICAL_SKILLS:', '').split(',') if s.strip()]
#                 elif line.startswith('ADDITIONAL_SKILLS:'):
#                     skills_dict['additional'] = [s.strip() for s in line.replace('ADDITIONAL_SKILLS:', '').split(',') if s.strip()]
            
#             print(f"Parsed skills dict: {skills_dict}")
            
#             # Check if we got any skills
#             total_skills = len(skills_dict['languages']) + len(skills_dict['technical']) + len(skills_dict['additional'])
#             if total_skills == 0:
#                 print("No skills found in parsed response")
#                 return None
            
#             return skills_dict
#         else:
#             print(f"Unexpected GROQ response structure: {data}")
#             return None
            
#     except requests.exceptions.RequestException as e:
#         print(f"Network error extracting skills: {str(e)}")
#         return None
#     except Exception as e:
#         print(f"Error extracting skills: {str(e)}")
#         import traceback
#         traceback.print_exc()
#         return None


# def generate_quiz_from_topic(request, topic, extracted_skills=None):
#     """Generate quiz from a topic using GROQ API"""
#     try:
#         prompt = f"""
#         Generate exactly 10 multiple-choice questions based on: "{topic}".

#         Create practical and technical questions that test real knowledge and understanding.
#         Mix different difficulty levels from basic to intermediate.

#         Format strictly as:
#         Question?
#         A) option
#         B) option
#         C) option
#         D) option
#         Correct answer: A

#         Separate each question with a blank line.
#         """

#         headers = {
#             "Authorization": f"Bearer {GROQ_API_KEY}",
#             "Content-Type": "application/json",
#         }

#         payload = {
#             "model": GROQ_MODEL,
#             "messages": [
#                 {"role": "system", "content": "You are an expert quiz generator. Create high-quality technical questions with clear, unambiguous answers."},
#                 {"role": "user", "content": prompt},
#             ],
#             "temperature": 0.3,
#             "max_tokens": 2000,
#         }

#         response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
        
#         if response.status_code != 200:
#             return render(request, "generate_question.html", {
#                 "error": f"Quiz generation failed: {response.status_code}",
#                 "extracted_skills": extracted_skills
#             })

#         data = response.json()

#         if "choices" in data and len(data["choices"]) > 0:
#             quiz_content = data["choices"][0]["message"]["content"].strip()
            
#             # Parse and save questions to database
#             questions_saved = parse_and_save_questions(quiz_content)
            
#             if questions_saved > 0:
#                 return redirect("take_quiz")
#             else:
#                 return render(request, "generate_question.html", {
#                     "error": "Failed to parse generated questions. Please try again.",
#                     "extracted_skills": extracted_skills
#                 })
#         else:
#             return render(request, "generate_question.html", {
#                 "error": "Failed to generate quiz questions.",
#                 "extracted_skills": extracted_skills
#             })

#     except Exception as e:
#         return render(request, "generate_question.html", {
#             "error": f"Error generating quiz: {str(e)}",
#             "extracted_skills": extracted_skills
#         })


# def parse_and_save_questions(quiz_content):
#     """Parse quiz content and save to database"""
#     try:
#         from .models import Quiz
        
#         # Clear existing questions
#         Quiz.objects.all().delete()
        
#         questions = quiz_content.split("\n\n")
#         questions_saved = 0
        
#         for q in questions:
#             lines = [line.strip() for line in q.split("\n") if line.strip()]
            
#             if len(lines) < 6:  # Question + 4 options + correct answer
#                 continue
                
#             question_text = lines[0].strip()
#             if not question_text:
#                 continue
                
#             options = []
#             correct_answer_line = ""
            
#             for line in lines[1:]:
#                 if line.startswith(('A)', 'B)', 'C)', 'D)')):
#                     options.append(line[2:].strip())
#                 elif line.startswith('Correct answer:'):
#                     correct_answer_line = line
            
#             if len(options) != 4 or not correct_answer_line:
#                 continue
                
#             # Extract correct answer
#             correct_letter = correct_answer_line.split(":")[-1].strip().upper()
#             correct_option = {"A": 1, "B": 2, "C": 3, "D": 4}.get(correct_letter)
            
#             if correct_option is None:
#                 continue
            
#             # Save to database
#             Quiz.objects.create(
#                 question=question_text,
#                 option1=options[0],
#                 option2=options[1],
#                 option3=options[2],
#                 option4=options[3],
#                 correct_option=correct_option,
#             )
#             questions_saved += 1
        
#         return questions_saved
        
#     except Exception as e:
#         print(f"Error parsing questions: {str(e)}")
#         return 0


# def take_quiz(request):
#     quizzes = Quiz.objects.all()
#     if request.method == "POST":
#         score = 0
#         total_questions = quizzes.count()
#         for quiz in quizzes:
#             selected = request.POST.get(f"q{quiz.id}")
#             if selected and int(selected) == quiz.correct_option:
#                 score += 1
#         rating = "Excellent" if score > total_questions * 0.8 else "Good" if score > total_questions * 0.5 else "Needs Improvement"
#         return render(request, "result.html", {"score": score, "total": total_questions, "rating": rating})
#     return render(request, "take_quiz.html", {"quizzes": quizzes})

# #chatbot

# from django.shortcuts import render
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# import openai
# import json



def chatbot(request):
    # Set initial question for the interview
    first_question = "Tell me about yourself. What motivates you to pursue this role?"
    return render(request, 'chatbot.html', {'first_question': first_question})

@csrf_exempt
def process_question(request):
    if request.method == 'POST':
        try:
            import json
            data = json.loads(request.body)
            user_response = data.get('response', '').strip()

            if not user_response:
                from django.http import JsonResponse
                return JsonResponse({
                    'status': 'error',
                    'message': 'Please provide a response.'
                })

            prompt = (
                f"The user answered: {user_response}. "
                "Analyze this response for an interview. "
                "Identify mistakes, suggest improvements. "
                "Provide it short in 30 words and give the next interview question."
            )

            headers = {
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": settings.GROQ_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are an interview coach. Ask questions, analyze responses, "
                            "identify mistakes, and provide constructive feedback."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.6,
                "max_tokens": 150
            }

            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            result = response.json()

            if "choices" not in result:
                from django.http import JsonResponse
                return JsonResponse({
                    'status': 'error',
                    'message': result
                })

            bot_response = result["choices"][0]["message"]["content"].strip()

            from django.http import JsonResponse
            return JsonResponse({
                'status': 'success',
                'response_message': bot_response
            })

        except Exception as e:
            from django.http import JsonResponse
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })








from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .models import *
from groq import Groq
from pypdf import PdfReader
import json

# ✅ Groq client
client = Groq(api_key=settings.GROQ_API_KEY)

# ✅ Valid Groq model
MODEL = "llama-3.3-70b-versatile"


def extract_text(file):
    file.seek(0)  # ⭐ VERY IMPORTANT
    reader = PdfReader(file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def upload_resume(request):
    if "email" not in request.session:
        return redirect("student_login")

    user = get_object_or_404(studentreg, email=request.session["email"])

    if request.method == "POST":
        pdf = request.FILES["resume"]

        # ✅ Save resume
        SkillMaterial.objects.create(user=user, pdf_file=pdf)

        # ✅ Extract text correctly
        text = extract_text(pdf)

        # ✅ Remove old extracted skills (VERY IMPORTANT)
        ExtractedSkill.objects.filter(user=user).delete()

        # Try GROQ API first, fallback if fails
        try:
            prompt = f"""
Extract skills from this resume text.
Categorize into language, technical, additional.

Return JSON ONLY:
{{
 "language": [],
 "technical": [],
 "additional": []
}}

Resume:
{text[:2000]}
"""

            res = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=800
            )

            data = json.loads(res.choices[0].message.content)

        except Exception as e:
            print(f"GROQ API failed: {e}")
            data = extract_skills_fallback(text)

        # ✅ Save extracted skills
        for category, skills in data.items():
            for skill in set(skills):  # avoid duplicates
                ExtractedSkill.objects.create(
                    user=user,
                    skill_name=skill,
                    category=category
                )

        return redirect("skill_list")

    return render(request, "upload_resume.html")


def extract_skills_fallback(text):
    """Fallback skill extraction using keyword matching"""
    text_lower = text.lower()
    
    # Define skill keywords
    language_skills = [
        'english', 'malayalam', 'hindi', 'tamil', 'kannada', 'telugu', 
        'french', 'german', 'spanish', 'japanese', 'chinese', 'arabic'
    ]
    
    technical_skills = [
        'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go',
        'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring',
        'html', 'css', 'bootstrap', 'tailwind', 'sass', 'less',
        'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
        'git', 'github', 'gitlab', 'bitbucket',
        'android', 'ios', 'flutter', 'react native', 'swift', 'kotlin',
        'machine learning', 'ai', 'data science', 'tensorflow', 'pytorch',
        'linux', 'windows', 'macos', 'ubuntu'
    ]
    
    additional_skills = [
        'communication', 'leadership', 'teamwork', 'problem solving',
        'project management', 'agile', 'scrum', 'devops',
        'testing', 'debugging', 'troubleshooting',
        'documentation', 'presentation', 'training',
        'research', 'analysis', 'design', 'creativity'
    ]
    
    # Extract skills found in text
    found_skills = {
        'language': [skill for skill in language_skills if skill in text_lower],
        'technical': [skill for skill in technical_skills if skill in text_lower],
        'additional': [skill for skill in additional_skills if skill in text_lower]
    }
    
    # Remove empty categories and ensure at least some skills are found
    if not any(found_skills.values()):
        # Add some default skills if nothing is found
        found_skills = {
            'language': ['English'],
            'technical': ['Computer Skills'],
            'additional': ['Communication']
        }
    
    return found_skills


def skill_list(request):
    user = get_object_or_404(studentreg, email=request.session["email"])
    skills = {}

    for s in ExtractedSkill.objects.filter(user=user):
        skills.setdefault(s.category, []).append(s.skill_name)

    return render(request, "skill_list.html", {"skills": skills})


def skill_quiz(request, skill):
    questions = SkillQuestion.objects.filter(skill_name=skill)

    if not questions.exists():
        # Try GROQ API first, fallback to predefined questions if API fails
        try:
            prompt = f"""
Generate 5 MCQs for {skill}.
Return JSON only.
"""

            res = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )

            data = json.loads(res.choices[0].message.content)

            for q in data:
                SkillQuestion.objects.create(
                    skill_name=skill,
                    question=q["question"],
                    option1=q["options"][0],
                    option2=q["options"][1],
                    option3=q["options"][2],
                    option4=q["options"][3],
                    correct_option=q["correct"]
                )
        except Exception as e:
            # Fallback to predefined questions
            print(f"GROQ API failed for quiz generation: {e}. Using fallback questions.")
            fallback_questions = generate_fallback_questions(skill)
            
            for q in fallback_questions:
                SkillQuestion.objects.create(
                    skill_name=skill,
                    question=q["question"],
                    option1=q["option1"],
                    option2=q["option2"],
                    option3=q["option3"],
                    option4=q["option4"],
                    correct_option=q["correct_option"]
                )

        questions = SkillQuestion.objects.filter(skill_name=skill)

    score = 0
    submitted = False

    if request.method == "POST":
        submitted = True
        for q in questions:
            ans = request.POST.get(str(q.id))
            if ans and int(ans) == q.correct_option:
                score += 1

    return render(request, "skill_quiz.html", {
        "questions": questions,
        "skill": skill,
        "score": score,
        "submitted": submitted
    })


def generate_fallback_questions(skill):
    """Generate fallback questions for different skills"""
    skill_lower = skill.lower()
    
    # Generic programming questions
    if any(lang in skill_lower for lang in ['python', 'java', 'javascript', 'c++', 'programming']):
        return [
            {
                "question": f"What is a variable in {skill}?",
                "option1": "A storage location with a name",
                "option2": "A function",
                "option3": "A loop",
                "option4": "A class",
                "correct_option": 1
            },
            {
                "question": f"What is a loop in {skill}?",
                "option1": "A variable",
                "option2": "A repetitive structure",
                "option3": "A function",
                "option4": "A class",
                "correct_option": 2
            },
            {
                "question": f"What is a function in {skill}?",
                "option1": "A variable",
                "option2": "A loop",
                "option3": "A reusable block of code",
                "option4": "A class",
                "correct_option": 3
            },
            {
                "question": f"What is debugging in {skill}?",
                "option1": "Writing code",
                "option2": "Finding and fixing errors",
                "option3": "Running code",
                "option4": "Deleting code",
                "correct_option": 2
            },
            {
                "question": f"What is syntax in {skill}?",
                "option1": "The rules for writing code",
                "option2": "A variable",
                "option3": "A function",
                "option4": "A loop",
                "correct_option": 1
            }
        ]
    
    # Language questions
    elif any(lang in skill_lower for lang in ['english', 'malayalam', 'hindi', 'language']):
        return [
            {
                "question": f"What is grammar in {skill}?",
                "option1": "Vocabulary",
                "option2": "Rules for sentence structure",
                "option3": "Pronunciation",
                "option4": "Writing",
                "correct_option": 2
            },
            {
                "question": f"What is vocabulary in {skill}?",
                "option1": "Grammar rules",
                "option2": "Collection of words",
                "option3": "Pronunciation",
                "option4": "Writing style",
                "correct_option": 2
            },
            {
                "question": f"What is communication in {skill}?",
                "option1": "Writing only",
                "option2": "Speaking only",
                "option3": "Exchanging information",
                "option4": "Reading only",
                "correct_option": 3
            },
            {
                "question": f"What is fluency in {skill}?",
                "option1": "Perfect grammar",
                "option2": "Large vocabulary",
                "option3": "Smooth and natural speech",
                "option4": "Perfect pronunciation",
                "correct_option": 3
            },
            {
                "question": f"What is comprehension in {skill}?",
                "option1": "Speaking ability",
                "option2": "Understanding what you read or hear",
                "option3": "Writing ability",
                "option4": "Grammar knowledge",
                "correct_option": 2
            }
        ]
    
    # Generic skill questions
    else:
        return [
            {
                "question": f"What is the most important aspect of {skill}?",
                "option1": "Practice",
                "option2": "Theory",
                "option3": "Tools",
                "option4": "Speed",
                "correct_option": 1
            },
            {
                "question": f"How do you improve your {skill} skills?",
                "option1": "Ignore feedback",
                "option2": "Practice regularly",
                "option3": "Avoid challenges",
                "option4": "Work alone always",
                "correct_option": 2
            },
            {
                "question": f"What is essential for mastering {skill}?",
                "option1": "Giving up quickly",
                "option2": "Avoiding mistakes",
                "option3": "Continuous learning",
                "option4": "Working without planning",
                "correct_option": 3
            },
            {
                "question": f"What helps in applying {skill} effectively?",
                "option1": "Ignoring best practices",
                "option2": "Understanding fundamentals",
                "option3": "Rushing through tasks",
                "option4": "Avoiding documentation",
                "correct_option": 2
            },
            {
                "question": f"What is important when learning {skill}?",
                "option1": "Memorizing everything",
                "option2": "Understanding concepts",
                "option3": "Skipping basics",
                "option4": "Avoiding practice",
                "correct_option": 2
            }
        ]


        
from .models import studentreg, Resumes   
def resume(request):
    if 'email' in request.session:  
        email = request.session['email']
        user = studentreg.objects.get(email=email)  
        resumedtls, created = Resumes.objects.get_or_create(jobseeker=user)
        if request.method == 'POST':
            resum = request.FILES.get('resume')
            if resum:
                resumedtls.resume_file = resum  
            resumedtls.save() 
            return redirect('findjob')
        return render(request, 'resumeupload.html')
    return render(request, 'resumeupload.html')

import requests
import urllib.parse
from groq import Groq  

RAPIDAPI_KEY = "5659871bb9msh0c1d0cf56ee7423p198b9ajsnac7cd20ccaa4"
RAPIDAPI_HOST = "youtube138.p.rapidapi.com"

def findJob(request):
    if 'email' not in request.session:
        return redirect('student_login')

    email = request.session['email']
    user = studentreg.objects.get(email=email)
    
    try:
        resumedtls = Resumes.objects.get(jobseeker=user)
    except Resumes.DoesNotExist:
        alert = "<script>alert('No resume found! Please complete your profile.');window.location.href='/jobseekprofile/';</script>"
        return HttpResponse(alert)
    
    jobs = Job.objects.all()
    resume_path = resumedtls.resume_file.path
    resume_text = extract_text_from_pdf(resume_path)
    resume_entities = extract_entities(resume_text)  

    # ✅ Keep only relevant skills
    relevant_skills = {
        "python", "java", "javascript", "c++", "html", "css", "ruby", "sql", "react", 
        "node.js", "angular", "vue.js", "swift", "go", "docker", "kubernetes", "aws", 
        "azure", "photoshop", "illustrator", "design", "ux/ui", "machine learning", 
        "data science", "deep learning", "artificial intelligence", "flutter", "django", "tensorflow"
    }

    resume_skills = {skill.lower() for skill in resume_entities if skill.lower() in relevant_skills}

    matched_jobs = []

    for job in jobs:
        job_keywords = set(job.title.lower().split()) | set(job.required_skills.lower().split())
        matched_keywords = resume_skills.intersection(job_keywords)
        match_score = len(matched_keywords) / len(job_keywords) if job_keywords else 0

        if match_score > 0:
            matched_jobs.append({
                "job": job,
                "score": match_score,
                "matched_keywords": matched_keywords
            })

    matched_jobs.sort(key=lambda x: x["score"], reverse=True)

    # ✅ Fetch 1-2 relevant tutorial videos using RapidAPI YouTube API
    recommended_videos = []
    
    for skill in list(resume_skills)[:2]:  # Get max 2 videos
        try:
            url = "https://youtube138.p.rapidapi.com/search/"
            querystring = {"q": f"{skill} tutorial", "hl": "en", "gl": "US"}
            headers = {
                "x-rapidapi-key": RAPIDAPI_KEY,
                "x-rapidapi-host": RAPIDAPI_HOST
            }
            
            response = requests.get(url, headers=headers, params=querystring)
            data = response.json()
            
            if "contents" in data:
                for item in data["contents"]:
                    if "video" in item:
                        video_id = item["video"]["videoId"]
                        video_url = f"https://www.youtube.com/embed/{video_id}"
                        
                        recommended_videos.append({
                            "video_url": video_url,
                            "description": f"Watch this tutorial to improve your {skill} skills."
                        })
                        break  # Only add one video per skill
        
        except Exception as e:
            print(f"Error fetching video for {skill}: {e}")

    return render(request, 'findjobs.html', {
        'matched_jobs': matched_jobs,
        'recommended_videos': recommended_videos
    })


from django.shortcuts import render, redirect
from .models import Profile
import requests

# API function to generate dynamic descriptions
from groq import Groq

def fetch_description(query):
    try:
        groq_client = Groq(api_key=settings.GROQ_API_KEY)
        response = groq_client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": query}]
        )
        if response and response.choices:
            return response.choices[0].message.content.strip()
        return ""
    except Exception as e:
        return ""

# # Example usage
# print(fetch_description("What is quantum computing?"))


# Main view to handle form submission and resume rendering
from django.shortcuts import render, redirect
from .models import Profile


def profile_view(request):
    if request.method == "POST":
        job_date_from = request.POST.get('job_date_from', '')
        job_date_to = request.POST.get('job_date_to', '')

        # If the date fields are empty strings, set them to None
        if not job_date_from:
            job_date_from = None
        if not job_date_to:
            job_date_to = None          
        profile = Profile(
            name=request.POST.get('name', ''),
            skills=",".join(request.POST.getlist('skills')),  # Join multiple skills into a string
            title=request.POST.get('title', ''),
            address=request.POST.get('address', ''),
            email=request.POST.get('email', ''),
            social=request.POST.get('social', ''),
            number=request.POST.get('number', ''),
            objective=request.POST.get('objective', ''),
            company_name=request.POST.get('company_name', ''),
            job_title=request.POST.get('job_title', ''),
            job_works=request.POST.get('job_works', ''),
            job_date_from=job_date_from,
            job_date_to=job_date_to,
            college_name=request.POST.get('college_name', ''),
            course=request.POST.get('course', ''),
            course_modules=request.POST.get('course_modules', ''),
            gpa=request.POST.get('gpa', ''),
            profile_picture=request.FILES.get('profile_picture'),
        )

        # Generate concise descriptions using updated minimalist prompts
        profile.profile_description = fetch_description(
            f"Write a brief professional summary for {profile.name}, a {profile.title} skilled in {profile.skills}, in 50 words or less."
        )
        profile.job_description = fetch_description(
            f"Write a short job description for the role of {profile.job_title} at {profile.company_name}, highlighting {profile.job_works} in 50 words or less."
        )

        profile.save()

        return redirect("resume", profile_id=profile.id)

    resumes = Profile.objects.all()
    return render(request, "resumeform.html", {"resumes": resumes})



def resume_view(request, profile_id):
    profile = Profile.objects.get(id=profile_id)
    return render(request, "resume.html", {"profile": profile})

def deleteresume(request,id):
    profile = Profile.objects.get(id=id)
    profile.delete()
    return redirect("generateresume")



def agencylist(request):
    agency = Agency.objects.all()
    return render(request, 'agencylist.html', {'agency':agency})


def deleteagency(request,id):
    agency = Agency.objects.get(id=id)
    agency.delete()
    return redirect('agencylist')




def joblist(request):
    jobs = Job.objects.all()
    return render(request, 'joblist.html', {'jobs':jobs})


def deletejob(request,id):
    jobs = Job.objects.get(id=id)
    jobs.delete()
    return redirect('joblist')






import json
import requests
from django.http import JsonResponse
from django.shortcuts import render
from django.conf import settings

def chatbot1(request):
    if request.method == 'GET':
        return render(request, 'chatbot1.html')

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')

            payload = {
                "model": getattr(settings, "GROQ_MODEL"),
                "messages": [
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.2,
                "max_tokens": 200
            }

            headers = {
                "Authorization": f"Bearer {getattr(settings, 'GROQ_API_KEY')}",
                "Content-Type": "application/json"
            }

            resp = requests.post(getattr(settings,"GROQ_API_URL"),
                                 headers=headers, json=payload, timeout=60)

            resp_json = resp.json()

            if "choices" not in resp_json:
                error_msg = resp_json.get("error", {}).get("message", "API error occurred")
                return JsonResponse({"response": f"Error: {error_msg}"})

            reply = resp_json["choices"][0]["message"]["content"].strip()

            return JsonResponse({"response": reply})

        except Exception as e:
            return JsonResponse({"response": f"Error: {str(e)}"})

    return JsonResponse({'response': 'Invalid request method'}, status=405)