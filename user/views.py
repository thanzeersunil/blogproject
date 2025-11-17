from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.models import User
from .models import UserProfile
from django.contrib import messages
from django.contrib.auth import authenticate, login, update_session_auth_hash, logout
from django.contrib.auth.decorators import login_required
from .models import Blog,Comments
from django.core.paginator import Paginator
from .models import UserProfile
from django.db.models import Count
# Create your views here.

def register(request):
    
    if request.method=='POST':
        username=request.POST['username']
        first_name=request.POST['first_name']
        last_name=request.POST['last_name']
        email=request.POST['email']
        password=request.POST['password']
        contact_number=request.POST.get('contact_number')
        profile_pic=request.FILES.get('profile_pic')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')

        user = User.objects.create_user(username=username,first_name=first_name,last_name=last_name,email=email,password=password)

        UserProfile.objects.create(user=user,contact_number=contact_number,profile_pic=profile_pic)

        messages.success(request,"Account created successfully!")
        return redirect('login')
    
    return render(request,'user/register.html')


def login_user(request):

    if request.method=='POST':
        username=request.POST['username']
        password=request.POST['password']

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, 'Invalid username or password')
            return redirect('login')
        
        if not user.is_active:
            messages.error(request, 'Your account is blocked by admin')
            return redirect('login')
        
        user=authenticate(request,username=username,password=password)

        if user is not None:

            if user.is_superuser:
                login(request, user)
                return redirect('admin_dashboard')
            
            if user.is_active:
                login(request, user)
                messages.success(request,f'welcome {username}')
                return redirect('home')
            
        else:
            messages.error(request,'Invalid username or password')
            return redirect('login')

    return render(request,'user/login.html')


@login_required
def logout_user(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


def home(request):
    query = request.GET.get('q')

    if query:
        blogs=Blog.objects.filter(blog_status=True,title__icontains=query).annotate(comment_count=Count('comments')).order_by('-create_date')
    else:
        blogs = Blog.objects.filter(blog_status=True).annotate(comment_count=Count('comments')).order_by('-create_date')

    paginator=Paginator(blogs,3)
    page=request.GET.get('page')
    blogs=paginator.get_page(page)
    
    return render(request, 'user/home.html', {'blogs': blogs})


@login_required
def profile(request):
    user = request.user
    profile = UserProfile.objects.get(user=user)

    if request.method == 'POST':
        username=request.POST.get('username')
        first_name=request.POST.get('first_name')
        last_name=request.POST.get('last_name')
        email=request.POST.get('email')
        contact=request.POST.get('contact_number')
        pic=request.FILES.get('profile_pic')
        password=request.POST.get('password')

        user.username=username
        user.first_name=first_name
        user.last_name=last_name
        user.email=email
        if password:
            user.set_password(password)
            update_session_auth_hash(request, user)
        user.save()

        if contact:
            profile.contact_number=contact
        if pic:
            profile.profile_pic=pic
        profile.save()

        messages.success(request,'Profile updated successfully')
        return redirect('profile')
    
    return render(request,'user/profile.html',{'user':user,'profile':profile})


@login_required
def create_blog(request):
    if request.method=='POST':
        title=request.POST.get('title')
        content=request.POST.get('content')
        img=request.FILES.get('blog_img')

        Blog.objects.create(
            user=request.user,
            title=title,
            content=content,
            blog_img=img,
            blog_status=True
        )
        messages.success(request,'Blog created successfully')
        return redirect('my_blogs')
    
    return render(request,'user/blog_form.html',{'blog':None})



@login_required
def my_blogs(request):
    blogs=Blog.objects.filter(user=request.user).order_by('-create_date')
    return render(request,'user/my_blogs.html',{'blogs':blogs})


@login_required
def edit_blog(request,id):
    blog=get_object_or_404(Blog,id=id,user=request.user)

    if request.method=='POST':
        blog.title=request.POST.get('title')
        blog.content=request.POST.get('content')

        if request.FILES.get('blog_img'):
            blog.blog_img=request.FILES.get('blog_img')

        blog.save()
        messages.success(request,'Blog updated successfully')
        return redirect('my_blogs')
    
    return render(request,'user/blog_form.html',{'blog':blog})


@login_required
def blog_detail(request, id):
    blog = get_object_or_404(Blog, id=id)
    comments = Comments.objects.filter(blog=blog).order_by('-cmt_date')
    comment_count=comments.count()

    if request.method == 'POST':
        comment_text = request.POST.get('comment')
        if comment_text:
            Comments.objects.create(
                user=request.user,
                blog=blog,
                blog_cmt=comment_text
            )
            messages.success(request,'Comment added')
            return redirect('blog_detail',id=id)

    return render(request, 'user/blog_detail.html', {'blog': blog,'comments':comments,'comment_count':comment_count})


@login_required
def delete_blog(request, id):
    blog = get_object_or_404(Blog, id=id, user=request.user)

    if request.method == "POST":
        blog.delete()
        messages.success(request, "Blog deleted successfully!")
        return redirect("my_blogs")

    # Show confirmation page
    return render(request, "user/delete_blog.html", {"blog": blog})


@login_required
def edit_comment(request,id):
    comment = get_object_or_404(Comments,id=id)
    
    if comment.user!=request.user:
        messages.error(request,'You are not allowed to edit this comment')
        return redirect('blog_detail',id=comment.blog.id)
    
    if request.method=='POST':
        comment_text = request.POST.get('comment')
        if comment_text:
            comment.blog_cmt=comment_text
            comment.save()
            messages.success(request,'Comment updated successfully')
            return redirect('blog_detail',id=comment.blog.id)
        
    return render(request,"user/edit_comment.html",{'comment':comment})


@login_required
def delete_comment(request, id):
    comment = get_object_or_404(Comments, id=id)

    # Permission check
    if comment.user == request.user or comment.blog.user == request.user:
        comment.delete()
        messages.success(request, "Comment deleted successfully!")
        return redirect('blog_detail', id=comment.blog.id)
    else:
        messages.error(request, "You are not allowed to delete this comment.")
        return redirect('blog_detail', id=comment.blog.id)
    

def forgot_password(request):
    if request.method=='POST':
        username=request.POST.get('username')
        new_password=request.POST.get('password')

        try:
            user=User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            messages.success(request,"Password reset successful. Please login")
            return redirect('login')
        except User.DoesNotExist:
            messages.error(request,"username not found")
            return redirect('forgot_password')
    
    return render(request,'user/forgot_password.html')


def index(request):
    return render(request,'user/base.html')


