from django.shortcuts import render,redirect
from django.contrib import  messages
from chat.models import User
from .services.auth_services import AuthService, ForgetPasswordService
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from .services.email_services import simpleEmail


# Create your views here.
def signup(request):
    if request.method == "POST":
        email = request.POST.get('email')
        name = request.POST.get('name')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Check Password
        if password != confirm_password:
            messages.error(request,"Password Not Matched")
            return render(request,'website/register.html')
        # Check email exists or not
        if User.objects.filter(email=email,is_verified=1).exists():
            messages.error(request, 'Email Is Already Exists.')
            return render(request, 'website/register.html')
        # Resend verification
        user = User.objects.filter(email=email,is_verified=0).first()
        print("--------->",user)
        if user:
            token_link = AuthService.generate_verification_link(request,user)
            print("Resend Email:", token_link)
            simpleEmail("Account Activation Link", f"To Activate your account Click On The Link {token_link}", email)
            messages.error(request, 'Email Already Exists Please Verify Email')
            return render(request, 'website/register.html')
        user = User.objects.create_user(email=email,password=password,name=name,role="user")
        user.save()
        """Generate Token link for new email verification"""
        token_link = AuthService.generate_verification_link(request, user)
        print("--------new token_link---->", token_link)
        messages.success(request, 'Signup successful! Please Verify account.')
        simpleEmail("Account Created", f"Your account is created..{token_link}", email)
        return redirect('/signup')
    return render(request,"website/register.html")

def verification_link(request,uidb64,token):
    res = AuthService.verify_email(request, uidb64, token)
    print("verification link data :", res)
    messages.success(request,"Verification successfull")
    return redirect('/signup')

def login_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user =authenticate(request,email=email,password=password)
        print("-------------->", user)
        if user is None:
            messages.error(request,"Invalid Credentials")
            return redirect('/')
        login(request,user)
        return redirect('/dashboard')
    return render(request,"website/login2.html")


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('/')

def dashboard(request):
    return render(request,"website/dashboard.html")

def userProfile(request):
    return render(request,"website/user_profile.html")

def userUpdateProfile(request,id):
    if request.method == "POST":
        email = request.POST.get('email')
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        bio = request.POST.get('bio')
        date_of_birth = request.POST.get('date_of_birth')
        print("Updated Value", email, name, mobile, bio, date_of_birth)
        user = User.objects.get(id=id)
        user.name=name
        user.mobile=mobile
        user.bio=bio.strip()
        user.date_of_birth=date_of_birth
        user.save()
        return redirect("/user_profile")
    return render(request,"website/user_profile.html")



def forgetPassword(request):
    if request.method == "POST":
        email = request.POST.get("email")
        user = User.objects.filter(email=email).first()
        if user:
            restLink = ForgetPasswordService.generate_link_for_resetpassword(request, user)
            simpleEmail("Account Reset", f"Reset account Link :  {restLink}", user.email)
            print("-----------reset Link--->",restLink)
            messages.info(request,"Please Check Your Email For Rest Password.")
            return redirect('/')
    messages.error(request,"Rest Email Address Not Found")
    return redirect('/')


def restPasswordLink(request,uidb64,token):
    if request.method == "POST":
        print("in post method :", uidb64, token)
        password = request.POST.get('password')
        Cpassword = request.POST.get('confirmPassword')
        if password != Cpassword:
            messages.error(request,"Password & Confirm Password Not Matched")
            return render(request,'website/set_new_password.html', {'uid':uidb64, 'token':token})
        if len(password) < 6:
            messages.error(request, "Password Length Must Be 6")
            return render(request, 'website/set_new_password.html', {'uid': uidb64, 'token': token})

        res = ForgetPasswordService.verify_rest_password(request,uidb64,token,password)
        if res:
            messages.success(request,"password Rest Successfully")
            return redirect('/')
        else:
            messages.success(request, "password Rest Unsuccessful")
            return redirect('/')
    params = {'uid':uidb64, 'token':token}
    return render(request,'website/set_new_password.html', params)
