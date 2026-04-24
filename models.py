from django.db import models # type: ignore

# Create your models here.
class studentreg(models.Model):
    name=models.CharField(max_length=100,null=True,blank=True)
    regno=models.CharField(max_length=10,null=True,blank=True)
    add=models.CharField(max_length=500,null=True,blank=True)
    gender_choices=(
        ('MALE','male'),
        ('FEMALE','female'),
        ('OTHERS','others'),
        )
    gender=models.CharField(choices=gender_choices,max_length=10,null=True,blank=True)
    course_choices=(
        ('BCA','bca'),
        ('CS','cs'),
        ('EL','el'),
        ('BCOM','bcom'),
    )
    course=models.CharField(choices=course_choices,max_length=10,null=True,blank=True)
    sem_choices=(
        (1,1),
        (2,2),
        (3,3),
        (4,4),
        (5,5),
        (6,6),
    )
    sem=models.IntegerField(choices=sem_choices,null=True,blank=True)
    dob=models.DateField(null=True,blank=True)
    phno=models.IntegerField(null=True,blank=True)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=10)
    profilepic=models.ImageField(upload_to='profilepic/',blank=True,null=True)
    def __str__(self):
        return self.name
    
    
    
class staffreg(models.Model):
    name=models.CharField(max_length=100,null=True,blank=True)
    gender_choices=(
        ('MALE','male'),
        ('FEMALE','female'),
        ('OTHERS','others'),
        )
    gender=models.CharField(choices=gender_choices,max_length=10,null=True,blank=True)
    department_choices=(
        ('BCA','bca'),
        ('CS','cs'),
        ('EL','el'),
        ('BCOM','bcom'),
    )
    department=models.CharField(choices=department_choices,max_length=25,null=True,blank=True)
    verify_no=models.CharField(max_length=12,null=True,blank=True)
    phno=models.IntegerField(null=True,blank=True)
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=10)
    profilepic=models.ImageField(upload_to='profilepic/',blank=True,null=True)
    def __str__(self):
        return self.name
    
 
    
    

class studentfeed(models.Model):
    student = models.ForeignKey(studentreg,on_delete=models.CASCADE)  # Optional
    feedback = models.TextField()  # Required
    submitted_at = models.DateTimeField(auto_now_add=True)  # Timestamp

    def __str__(self):
        return f"Feedback by {self.student.name or 'Anonymous'}"

class stafffeed(models.Model):
    staff = models.ForeignKey(staffreg,on_delete=models.CASCADE)  # Optional
    feedback = models.TextField()  # Required
    submitted_at = models.DateTimeField(auto_now_add=True)  # Timestamp

    def __str__(self):
        return f"Feedback by {self.staff.name or 'Anonymous'}"
    



class Note(models.Model):
    staff = models.ForeignKey(staffreg, on_delete=models.CASCADE, related_name='note')
    title = models.CharField(max_length=200, help_text="Title of the note")
    content = models.TextField(help_text="Content of the note")
    file = models.FileField(upload_to='tasks/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, help_text="Date and time the note was created")
    

    # String Representation
    def __str__(self):
        return self.title


class OnlineClass(models.Model):
    title = models.CharField(max_length=255)
    video_file = models.FileField(upload_to='videos/', null=True, blank=True)
    description = models.CharField(max_length=255)
    staff = models.ForeignKey(staffreg, on_delete=models.CASCADE, related_name='classes')  # Related name adjusted for clarity
    links = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title


class Agency(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)  # Ensure to hash passwords
    birth_date = models.DateField()
    address = models.TextField()
    proof = models.CharField(max_length=255)  # Assuming this is a reference to identification
    phone_number = models.CharField(max_length=15)  # Adjust the length as necessary
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES)
    profile_pic = models.FileField(upload_to='profile', blank=True, null=True)
    file = models.FileField(upload_to='aadhar/', blank=True, null=True)
    def __str__(self):
        return self.full_name

class agencyfeed(models.Model):
    agency = models.ForeignKey(Agency,on_delete=models.CASCADE)  # Optional
    feedback = models.TextField()  # Required
    submitted_at = models.DateTimeField(auto_now_add=True)  # Timestamp

    def __str__(self):
        return f"Feedback by {self.agency.full_name or 'Anonymous'}"
    
class Job(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE)
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255)
    required_skills = models.CharField(max_length=200)
    posted_date = models.DateField(auto_now_add=True)
    contact_phone = models.IntegerField()
    file = models.FileField(upload_to='tasks/', blank=True, null=True)

    def __str__(self):
        return self.title
    
class JobApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    student = models.ForeignKey(studentreg, on_delete=models.CASCADE)
    message = models.TextField(blank=True, null=True) 
    file = models.FileField(upload_to='resumes/', blank=True, null=True)
    applied_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')  # Status field

    class Meta:
        unique_together = ('job', 'student')  # Ensures one worker can only apply to a job once

    def __str__(self):
        return f"{self.student.name} {self.student.regno} - {self.job.title} ({self.status})"
    
from django.db import models
from django.db import models
from .models import studentreg


class SkillMaterial(models.Model):
    user = models.ForeignKey(studentreg, on_delete=models.CASCADE,null=True)
    pdf_file = models.FileField(upload_to="skill_materials/")
    uploaded_at = models.DateTimeField(auto_now_add=True)


class ExtractedSkill(models.Model):
    CATEGORY_CHOICES = (
        ("language", "Language"),
        ("technical", "Technical"),
        ("additional", "Additional"),
    )

    user = models.ForeignKey(studentreg, on_delete=models.CASCADE,null=True)
    skill_name = models.CharField(max_length=100)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)

    def __str__(self):
        return self.skill_name


class SkillQuestion(models.Model):
    skill_name = models.CharField(max_length=100)
    question = models.TextField()

    option1 = models.CharField(max_length=255)
    option2 = models.CharField(max_length=255)
    option3 = models.CharField(max_length=255)
    option4 = models.CharField(max_length=255)

    correct_option = models.IntegerField()  # 1–4
    
    
    
class Resumes(models.Model):
    jobseeker = models.ForeignKey(studentreg, on_delete=models.CASCADE)
    resume_file = models.FileField(upload_to='resumes/')

from django.db import models

class Profile(models.Model):
    name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10)
    title = models.CharField(max_length=50)
    address = models.CharField(max_length=100)
    email = models.EmailField()
    social = models.URLField(blank=True)
    number = models.PositiveBigIntegerField()
    objective = models.TextField()
    company_name = models.CharField(max_length=100,blank=True)
    job_title = models.CharField(max_length=50,blank=True)
    job_works = models.TextField(blank=True)
    job_date_from = models.DateField(blank=True,null=True)
    job_date_to = models.DateField(blank=True,null=True)
    college_name = models.CharField(max_length=100)
    course = models.CharField(max_length=50)
    course_modules = models.TextField()
    gpa = models.DecimalField(max_digits=2, decimal_places=1)
    skills = models.CharField(max_length=150)
    profile_description = models.TextField(blank=True, null=True)
    job_description = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to="pics", blank=True, null=True)

    def __str__(self):
        return self.name
