from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post


POSTS_PER_PAGE = 10
User = get_user_model()


def visible_posts(user=None):
    public = Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )
    if user and user.is_authenticated:
        public |= Q(author=user)
    return Post.objects.filter(public).select_related(
        'author', 'category', 'location',
    )


def paginate_posts(request, posts):
    posts = posts.annotate(comment_count=Count('comments')).order_by(
        '-pub_date', '-pk',
    )
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


def index(request):
    return render(request, 'blog/index.html', {
        'page_obj': paginate_posts(request, visible_posts()),
    })


def render_post(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, post_id):
    post = get_object_or_404(visible_posts(request.user), pk=post_id)
    return render_post(request, post, CommentForm())


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    posts = visible_posts().filter(category=category)
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': paginate_posts(request, posts),
    })


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    owner = request.user if request.user == profile_user else None
    posts = visible_posts(owner).filter(author=profile_user)
    return render(request, 'blog/profile.html', {
        'profile': profile_user,
        'page_obj': paginate_posts(request, posts),
    })


@login_required
def edit_profile(request):
    data = request.POST if request.method == 'POST' else None
    form = ProfileForm(data, instance=request.user)
    if form.is_valid():
        profile_user = form.save()
        return redirect('blog:profile', username=profile_user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm()
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(visible_posts(request.user), pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(instance=post)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(visible_posts(request.user), pk=post_id)
    if post.author != request.user:
        raise PermissionDenied
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post),
    })


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(visible_posts(request.user), pk=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render_post(request, post, form)


def get_owned_comment(request, post_id, comment_id):
    post = get_object_or_404(visible_posts(request.user), pk=post_id)
    return get_object_or_404(
        Comment, post=post, pk=comment_id, author=request.user,
    )


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_owned_comment(request, post_id, comment_id)
    data = request.POST if request.method == 'POST' else None
    form = CommentForm(data, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'comment': comment,
        'form': form,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_owned_comment(request, post_id, comment_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
