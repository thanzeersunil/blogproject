from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from user.models import Blog,UserProfile
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
 
# Create your views here.

def admin_only(view_func):
    return user_passes_test(lambda user:user.is_superuser)(view_func)

@admin_only
def admin_dashboard(request):
    total_users= User.objects.count()
    total_posts= Blog.objects.count()
    active_posts=Blog.objects.filter(blog_status=True).count()
    inactive_posts=Blog.objects.filter(blog_status=False).count()

    return render(request,'admin/dashboard.html',{
        'total_users':total_users,
        'total_posts':total_posts,
        'active_posts':active_posts,
        'inactive_posts':inactive_posts
        })


@admin_only
def manage_users(request):
    query=request.GET.get('q')
    if query:
        users=User.objects.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(userprofile__contact_number__icontains=query)
        ).order_by('id')

    else:
        users=User.objects.all().order_by('id')
    return render(request,'admin/manage_users.html',{'users':users,'query':query})

@admin_only
def block_user(request,id):
    user=get_object_or_404(User,id=id)

    if user.is_superuser:
        messages.error(request,"superuser cannot be blocked")
        return redirect('manage_users')
    
    user.is_active=False
    user.save()
    messages.success(request,"user blocked successfully")
    return redirect('manage_users')

@admin_only
def unblock_user(request,id):
    user=get_object_or_404(User,id=id)

    user.is_active=True
    user.save()
    messages.success(request,'user unblocked successfully')
    return redirect('manage_users')


@admin_only
def delete_user(request,id):
    user=get_object_or_404(User,id=id)

    if user.is_superuser:
        messages.error(request,'superuser cannot be deleted')
        return redirect('manage_users')
    
    user.delete()
    messages.success(request,'user deleted')
    return redirect('manage_users')

@admin_only
def manage_posts(request):

    query=request.GET.get('q')
    if query:
        posts=Blog.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |            
            Q(user__username__icontains=query)).order_by('id')
    else:
        posts = Blog.objects.all().order_by('id')

    paginator=Paginator(posts,5)
    page_number=request.GET.get('page')
    posts_page=paginator.get_page(page_number)

    return render(request,'admin/manage_posts.html',{'posts':posts_page,'query':query})



@admin_only
def block_post(request,id):
    post=get_object_or_404(Blog,id=id)
    post.blog_status=False
    post.save()
    messages.success(request,'Post blocked')
    return redirect('manage_posts')


@admin_only
def unblock_post(request,id):
    post=get_object_or_404(Blog,id=id)
    post.blog_status=True
    post.save()
    messages.success(request,'Post unblocked')
    return redirect('manage_posts')


@admin_only
def delete_post(request,id):
    post=get_object_or_404(Blog,id=id)
    post.delete()
    messages.success(request,'Post deleted')
    return redirect('manage_posts')


