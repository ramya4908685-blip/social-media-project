from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Post, Comment, Like, Follow, Profile
from .forms import PostForm  # Import PostForm from forms.py instead!


# ---------------- HOME ----------------

def home(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'social/home.html', {'posts': posts})


# ---------------- REGISTER ----------------

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            return render(request, "social/register.html",
                          {"error": "Username already exists"})

        user = User.objects.create_user(
            username=username,
            password=password
        )

        Profile.objects.create(user=user)

        return redirect("login")

    return render(request, "social/register.html")


# ---------------- LOGIN ----------------

def login_view(request):
    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("home")

        return render(
            request,
            "social/login.html",
            {"error": "Invalid username or password"}
        )

    return render(request, "social/login.html")


# ---------------- LOGOUT ----------------

def logout_view(request):
    logout(request)
    return redirect("login")
# ---------------- PROFILE ----------------

@login_required
def profile(request):

    profile, created = Profile.objects.get_or_create(user=request.user)

    posts = Post.objects.filter(user=request.user)

    followers = Follow.objects.filter(following=request.user).count()

    following = Follow.objects.filter(follower=request.user).count()

    context = {
        "profile": profile,
        "posts": posts,
        "followers": followers,
        "following": following,
    }

    return render(request, "social/profile.html", context)


# ---------------- LIKE ----------------

@login_required
def like_post(request, post_id):

    post = get_object_or_404(Post, id=post_id)

    Like.objects.get_or_create(
        user=request.user,
        post=post
    )

    return redirect("home")


# ---------------- COMMENT ----------------

@login_required
def comment_post(request, post_id):

    if request.method == "POST":

        post = get_object_or_404(Post, id=post_id)

        text = request.POST["text"]

        Comment.objects.create(
            post=post,
            user=request.user,
            text=text
        )

    return redirect("home")


# ---------------- EDIT ----------------

@login_required
def edit_post(request, post_id):

    post = get_object_or_404(
        Post,
        id=post_id,
        user=request.user
    )

    if request.method == "POST":

        post.content = request.POST["content"]

        post.save()

        return redirect("home")

    return render(
        request,
        "social/edit_post.html",
        {"post": post}
    )


# ---------------- DELETE ----------------

@login_required
def delete_post(request, post_id):

    post = get_object_or_404(
        Post,
        id=post_id,
        user=request.user
    )

    post.delete()

    return redirect("home")


# ---------------- FOLLOW ----------------

@login_required
def follow_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    if user != request.user:
        Follow.objects.get_or_create(
            follower=request.user,
            following=user
        )

    return redirect("home")


# ---------------- UNFOLLOW ----------------

@login_required
def unfollow_user(request, user_id):

    user = get_object_or_404(User, id=user_id)

    Follow.objects.filter(
        follower=request.user,
        following=user
    ).delete()

    return redirect("home")
@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile.bio = request.POST.get("bio")

        if "profile_image" in request.FILES:
            profile.profile_image = request.FILES["profile_image"]

        profile.save()

        return redirect("profile")

    return render(request, "social/edit_profile.html", {
        "profile": profile
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Post
from .forms import PostForm  # Import PostForm from forms.py instead!

# 1. Edit Post View View Logic
@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user) # Confirms ownership
    if request.method == 'POST':
        post.content = request.POST.get('content')
        if request.FILES.get('image'):
            post.image = request.FILES.get('image')
        post.save()
        return redirect('/') # Returns to home feed once updated
        
    return render(request, 'social/edit_post.html', {'post': post})

# 2. Delete Post View Logic
@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    post.delete()
    return redirect('/')
@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Update standard User model fields
        request.user.username = request.POST.get('username')
        request.user.save()
        
        # Update related Profile model fields (Bio & DP)
        profile = request.user.profile
        profile.bio = request.POST.get('bio')
        
        if request.FILES.get('profile_picture'):
            profile.profile_picture = request.FILES.get('profile_picture')
            
        profile.save()
        return redirect('profile')
        
    return render(request, 'social/edit_profile.html')
def create_post(request):
    if request.method == 'POST':
        # CRITICAL: request.FILES must be passed here
        form = PostForm(request.POST, request.FILES) 
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    else:
        form = PostForm()
    return render(request, 'social/create_post.html', {'form': form})
from django.db.models import Q
def search(request):
    query = request.GET.get('q', '')
    results = []
    
    if query:
        # Change 'author__username' to 'user__username'
        results = Post.objects.filter(
            Q(content__icontains=query) | Q(user__username__icontains=query)
        ).distinct().order_by('-created_at')
        
    return render(request, 'social/search_results.html', {'query': query, 'posts': results})
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Post

@login_required  # Ensures the user must be logged in to make a post
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')  # Safely grabs the uploaded file
        
        # Create the post object without saving it to the database immediately
        post = Post(
            content=content,
            image=image,
            user=request.user  # CRITICAL FIX: Links the post to the logged-in user
        )
        
        # Now save it to the database safely
        post.save()
        
        return redirect('home')
        
    return render(request, 'social/create_post.html')