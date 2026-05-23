from datetime import datetime

from django.shortcuts import render, redirect
from django.contrib import messages
from myapp.models import *
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect
from django.contrib.auth.models import User, Group



# Create your views here.
def login_get(request):
    return render(request, "Login.html")
def login_post(request):
    username = request.POST["username"]
    password = request.POST["password"]


    user = authenticate(request, username=username, password=password)
    if user is not None:
        if user.groups.filter(name="Admin").exists():
            login(request, user)
            return redirect('/myapp/Admin_home/')
        elif user.groups.filter(name="User").exists():
            login(request, user)
            return redirect('/myapp/userhome/')
    else:
        messages.warning(request, "Invalid username or password")
        return redirect('/myapp/login_get/')

def logout_view(request):
    logout(request)
    return redirect('/myapp/login_get/')

def Admin_home(request):
    user_count = Usertable.objects.count()
    complaint_count = Complaint.objects.count()
    feedback_count = feedback_table.objects.count()
    return render(request, "Admin/Admin home.html", {
        "user_count": user_count,
        "complaint_count": complaint_count,
        "feedback_count": feedback_count
    })
def view_user(request):
    a=Usertable.objects.all()
    return render(request, "Admin/view users.html",{"data":a})

def view_posts_admin(request):
    a=uploadpost.objects.all().order_by('-date')
    return render(request, "Admin/view posts risk.html",{"data":a})

def View_complaints(request):
    a=Complaint.objects.all()
    return render(request, "Admin/Complaints.html",{"data":a})
def send_reply(request,id):
    request.session['cid']=id
    return render(request, "Admin/Complaints.html")

def send_reply_post(request):
    reply=request.POST["reply"]
    cid=request.POST.get("cid")
    a=Complaint.objects.get(id=cid)
    a.reply=reply
    a.save()
    return redirect('/myapp/View_complaints/')

def Feedback(request):
    a=feedback_table.objects.all()
    return render(request, "Admin/Feedback.html",{"data":a})
def change_password(request):
    if request.method == "POST":
        currentpasspwrd = request.POST["currentpassword"]
        newpassword = request.POST["newpassword"]

        print(request.user)
        f = check_password(currentpasspwrd, request.user.password)
        if f:
            user = request.user
            user.set_password(newpassword)
            user.save()

            logout(request)

            # update_session_auth_hash(request,userm)
            messages.success(request, 'Password changed successfully')
            return redirect('/myapp/login_get/')
        else:
            logout(request)
            messages.success(request, 'Password updated successfully. Please lgin try again')
            return redirect('/myapp/login_get/')
    return render(request, "Admin/Change Password.html")

####################################################
from django.db.models import Q


def userhome(request):
    # 1. Get the current logged-in user from Usertable
    user = Usertable.objects.get(LOGIN=request.user)

    # 2. Process Posts
    posts = uploadpost.objects.all().order_by('-date')
    for i in posts:
        # Count total likes
        i.likes_count = like.objects.filter(UPLOADPOST=i).count()
        # Check if current user liked it
        i.user_has_liked = like.objects.filter(UPLOADPOST=i, USERID=user).exists()
        # Count comments
        i.comments_count = comment.objects.filter(UPLOADPOST=i).count()

    # 3. Process Suggestions (Unfollowed Users)
    # Get IDs of users you have already sent a request to
    sent_request_ids = Request.objects.filter(FROM=user).values_list('TO_id', flat=True)

    # Get users who are NOT you and NOT in the sent_request_ids list
    suggestions = Usertable.objects.exclude(
        Q(id=user.id) | Q(id__in=sent_request_ids)
    ).order_by('?')[:5]  # '?' provides a random shuffle

    return render(request, "User/userhome.html", {
        'data': posts,
        'suggestions': suggestions,
        'current_logged_user': user  # Added to show your own profile in sidebar
    })

def registration_view(request):
    if request.method == "POST":
        # Get data from POST request
        n = request.POST.get('name')
        p = request.POST.get('place')
        po = request.POST.get('post')
        e = request.POST.get('email')
        ph = request.POST.get('phone')
        img = request.FILES.get('photo')  # Handle file upload
        un = request.POST.get('username')
        ps = request.POST.get('password')

        if User.objects.filter(username=un).exists():
            messages.error(request, "Username already exists")
            return redirect('/myapp/login_get/')

        log_user = User.objects.create_user(username=un, password=ps, email=e)
        log_user.save()
        log_user.groups.add(Group.objects.get(name="User"))

        Usertable.objects.create(
            name=n,
            place=p,
            post=po,
            email=e,
            phone=ph,
            photo=img,
            LOGIN=log_user
        )

        messages.success(request, "Registration Successful!")
        return redirect('/myapp/login_get/')

    return render(request, 'User/Registration.html')


# ── views.py ──────────────────────────────────────────────────────────────────

def view_profile(request):
    data    = Usertable.objects.get(LOGIN_id=request.user.id)
    posts   = uploadpost.objects.filter(USER=data).order_by('-date')


    followers_count = Request.objects.filter(TO=data, status='accepted').count()


    following_count = Request.objects.filter(FROM=data, status='accepted').count()


    from django.db.models import Count
    posts = posts.annotate(
        likes_count    = Count('like', distinct=True),
        comments_count = Count('comment', distinct=True),
    )

    return render(request, 'User/View profile.html', {
        'data':             data,
        'posts':            posts,
        'followers_count':  followers_count,
        'following_count':  following_count,
    })

# --- EDIT PROFILE ---
def edit_profile(request):
    user_data = Usertable.objects.get(LOGIN_id=request.user.id)

    if request.method == "POST":
        user_data.name = request.POST.get('name')
        user_data.place = request.POST.get('place')
        user_data.post = request.POST.get('post')
        user_data.phone = request.POST.get('phone')

        # Only update photo if a new one is uploaded
        if request.FILES.get('photo'):
            user_data.photo = request.FILES.get('photo')

        user_data.save()
        messages.success(request, "Profile Updated!")
        return redirect('/myapp/view_profile/')

    return render(request, 'User/edit profile.html', {'data': user_data})

def view_reply(request):
    a=Complaint.objects.filter(USER__LOGIN_id=request.user.id)
    return render(request, "User/view reply.html",{"data":a})

def send_complaint(request):
    if request.method == "POST":
        complaint=request.POST["complaint"]
        a=Complaint()
        a.complaint=complaint
        a.reply='pending'
        a.date=datetime.datetime.now().today()
        a.USER=Usertable.objects.get(LOGIN_id=request.user.id)
        a.save()
        return redirect('/myapp/view_reply/')
    return render(request, "User/send complaint.html")
def view_feedback_user(request):
    a=feedback_table.objects.filter(USER__LOGIN_id=request.user.id)
    return render(request, "User/view feedback.html",{"data":a})
def send_feedback(request):
    if request.method == "POST":
        Feedback=request.POST["feedback"]
        rating=request.POST["rating"]
        a=feedback_table()
        a.feedback=Feedback
        a.rating=rating
        a.date=datetime.datetime.now().today()
        a.USER=Usertable.objects.get(LOGIN_id=request.user.id)
        a.save()
        return redirect('/myapp/view_feedback_user/')
    return render(request, "User/send feedback.html")



# from .nlp_utils import analyze_depression_stage

from .nlp_utils import detect_risk

def add_post(request):
    if request.method == "POST":
        caption = request.POST.get("caption", "")

        depression_status = detect_risk(caption)

        a = uploadpost()
        a.post = request.FILES.get("post")
        a.caption = caption
        a.date = datetime.datetime.now().today()
        a.USER = Usertable.objects.get(LOGIN_id=request.user.id)

        a.depression_stage = depression_status
        a.save()

        return redirect('/myapp/view_post/')
    return render(request, "User/add post.html")

def view_post(request):
    posts = uploadpost.objects.filter(USER__LOGIN_id=request.user.id).order_by('-date')
    user = Usertable.objects.get(LOGIN=request.user)
    for i in posts:
        i.likes_count = like.objects.filter(UPLOADPOST=i).count()
        i.user_has_liked = like.objects.filter(UPLOADPOST=i, USERID=user).exists()
        i.comments_count = comment.objects.filter(UPLOADPOST=i).count()
    return render(request, "User/view post.html", {"data": posts})


def edit_post(request,id):
    request.session['post_id'] = id
    a=uploadpost.objects.get(id=id)
    return render(request, "User/Edit post.html",{"data":a})
def delete_post(request,id):
    a=uploadpost.objects.get(id=id)
    a.delete()
    return redirect('/myapp/view_post/')
def edit_posts_po(request):
    caption = request.POST["caption"]
    a = uploadpost.objects.get(id=request.session['post_id'])
    if 'post' in request.FILES:
        posts = request.FILES["post"]
        a.post = posts
    a.caption = caption
    a.save()
    return redirect('/myapp/view_post/')

def view_others_post(request):
    a=uploadpost.objects.exclude(USER__LOGIN_id=request.user.id)
    return render(request, "User/view others post.html",{"data":a})
def view_other_user(request):
    a=Usertable.objects.exclude(LOGIN_id=request.user.id)
    return render(request, "User/view other users.html",{"data":a})

from django.shortcuts import redirect
from .models import uploadpost, Usertable, like
from django.contrib.auth.decorators import login_required


@login_required
def like_post(request, pid):
    user = Usertable.objects.get(LOGIN=request.user)
    post_obj = uploadpost.objects.get(id=pid)

    existing_like = like.objects.filter(USERID=user, UPLOADPOST=post_obj)

    if existing_like.exists():
        existing_like.delete()
    else:
        new_like = like(USERID=user, UPLOADPOST=post_obj, like_dislike="like")
        new_like.save()

    return redirect(request.META.get('HTTP_REFERER', '/myapp/userhome/'))


from datetime import datetime
from .models import comment




@login_required
def user_addcomment(request):
    if request.method == "POST":
        pid = request.POST.get('postid')
        comment_text = request.POST.get('comment')

        if not pid or not comment_text:
            return redirect(request.META.get('HTTP_REFERER', '/myapp/userhome/'))


        user = Usertable.objects.get(LOGIN=request.user)
        post_obj = uploadpost.objects.get(id=pid)

        # Create and save the comment
        new_comment = comment()
        new_comment.USERID = user
        new_comment.UPLOADPOST = post_obj
        new_comment.comment = comment_text
        new_comment.date = datetime.datetime.now().today()
        new_comment.status = "active"
        new_comment.save()


        return redirect(request.META.get('HTTP_REFERER', '/myapp/userhome/'))

    return redirect('/myapp/userhome/')
def view_comments(request,id):
    a=comment.objects.filter(UPLOADPOST__id=id)
    return render(request, "User/view comments.html",{"data":a})


def add_reply(request):
    if request.method == "POST":
        current_user = Usertable.objects.get(LOGIN=request.user)

        comment_id = request.POST.get('comment_id')
        reply_text = request.POST.get('reply_text')

        parent_comment = comment.objects.get(id=comment_id)

        now = datetime.datetime.now().today()

        new_reply = CommentReply(
            USERID=current_user,
            COMMENT=parent_comment,
            reply=reply_text,
            date=now.date(),
            time=now.time()
        )
        new_reply.save()


        return redirect(request.META.get('HTTP_REFERER', '/myapp/userhome/'))

    return redirect('/myapp/userhome/')


from django.shortcuts import render, get_object_or_404


# Ensure your models are imported: from .models import Usertable, uploadpost, Request

def view_other_users_profile(request, id):
    # 1. Get the user whose profile we are viewing
    viewed_user = get_object_or_404(Usertable, id=id)

    # 2. Get the currently logged-in user
    current_user = Usertable.objects.get(LOGIN=request.user)

    # 3. Explicitly fetch the posts so we can order them newest-first
    user_posts = uploadpost.objects.filter(USER=viewed_user).order_by('-date')

    # 4. Calculate Followers and Following
    # (Assuming status='accepted' means they are officially following)
    followers_count = Request.objects.filter(TO=viewed_user, status='accepted').count()
    following_count = Request.objects.filter(FROM=viewed_user, status='accepted').count()

    # 5. Check the current follow status to update the UI button
    follow_status = 'none'
    follow_record = Request.objects.filter(FROM=current_user, TO=viewed_user).first()

    if follow_record:
        follow_status = follow_record.status.lower()  # Will be 'pending' or 'accepted'

    context = {
        'data': viewed_user,
        'user_posts': user_posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'follow_status': follow_status
    }

    return render(request, 'User/View other users profile.html', context)


from django.shortcuts import redirect
import datetime


# Make sure your models are imported: from .models import Usertable, Request

def send_follow_request(request, id):
    # 1. Get the current logged-in user
    current_user = Usertable.objects.get(LOGIN=request.user)

    # 2. Get the target user they want to follow
    target_user = Usertable.objects.get(id=id)

    # 3. Check if a request/follow already exists between them
    existing_request = Request.objects.filter(FROM=current_user, TO=target_user).first()

    if existing_request:
        # Toggle OFF: If they are already following or requested, delete the request (Unfollow/Cancel)
        existing_request.delete()
    else:
        # Toggle ON: Create a new pending follow request
        new_request = Request(
            FROM=current_user,
            TO=target_user,
            date=datetime.date.today(),
            status='pending'
        )
        new_request.save()

    # 4. Refresh the page so the button instantly updates
    return redirect(request.META.get('HTTP_REFERER', f'/myapp/view_other_users_profile/{id}/'))


from django.shortcuts import render
from .models import Request, Usertable


def view_my_requests(request):


    current_user = Usertable.objects.get(LOGIN_id=request.user.id)

    sent_requests = Request.objects.filter(FROM=current_user).order_by('-date')
    received_requests = Request.objects.filter(TO=current_user).order_by('-date')

    context = {
        'sent_requests': sent_requests,
        'received_requests': received_requests,
    }
    return render(request, 'User/view friend request.html', context)


def accept_request(request,id):
    a=Request.objects.get(id=id)
    a.status = "accepted"
    a.save()
    return redirect('/myapp/view_my_requests/')

def reject_request(request,id):
    a=Request.objects.get(id=id)
    a.status = "rejected"
    a.save()
    return redirect('/myapp/view_my_requests/')

def user_change_paasword(request):
    if request.method == "POST":
        currentpasspwrd = request.POST["currentpassword"]
        newpassword = request.POST["newpassword"]

        print(request.user)
        f = check_password(currentpasspwrd, request.user.password)
        if f:
            user = request.user
            user.set_password(newpassword)
            user.save()

            logout(request)

            # update_session_auth_hash(request,userm)
            messages.success(request, 'Password changed successfully')
            return redirect('/myapp/login_get/')
        else:
            logout(request)
            messages.success(request, 'Password updated successfully. Please lgin try again')
            return redirect('/myapp/login_get/')
    return render(request, "user/Change Password.html")
