from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class UserProfile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='profiles',blank=True,null=True)
    contact_number = models.CharField(max_length=15,blank=True,null=True)

    def __str__(self):
        return '{}'.format(self.user.username)


class Blog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    content = models.TextField()
    blog_img = models.ImageField(upload_to='blogs',blank=True,null=True)
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)
    blog_status = models.BooleanField(default=True)

    def __str__(self):
        return '{}'.format(self.title)
    
class Comments(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    blog = models.ForeignKey(Blog, related_name='comments', on_delete=models.CASCADE)
    blog_cmt = models.TextField()
    cmt_date = models.DateTimeField(auto_now_add=True)
    cmt_update_daten= models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.blog.title}"