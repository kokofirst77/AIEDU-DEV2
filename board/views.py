from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Board, Comment
import calendar as cal_module
from datetime import date
import requests
import base64
import markdown as md_lib


def is_staff(user):
    return user.is_staff


# ── 홈 ──────────────────────────────────────────────────────────────
def home(request):
    notices    = Board.objects.filter(board_type='notice').order_by('-is_notice', '-created_at')[:5]
    data_posts = Board.objects.filter(board_type='data').order_by('-created_at')[:5]
    return render(request, 'home.html', {
        'notices':    notices,
        'data_posts': data_posts,
        'active_tab': 'home',
    })


# ── 게시판 목록 ──────────────────────────────────────────────────────
def board_list(request, board_type):
    if not request.user.is_authenticated:
        return redirect('accounts:login')

    board_name = '공지사항' if board_type == 'notice' else '학습자료'
    posts = Board.objects.filter(board_type=board_type)

    query = request.GET.get('q', '')
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(content__icontains=query))

    paginator = Paginator(posts, 10)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'board/list.html', {
        'page_obj':   page_obj,
        'board_type': board_type,
        'board_name': board_name,
        'query':      query,
        'active_tab': board_type,
    })


# ── 게시글 상세 ──────────────────────────────────────────────────────
def board_detail(request, board_type, pk):
    if not request.user.is_authenticated:
        return redirect('accounts:login')

    post = get_object_or_404(Board, pk=pk, board_type=board_type)

    # 조회수 증가
    post.views += 1
    post.save(update_fields=['views'])

    comments   = post.comments.all().order_by('created_at')
    board_name = '공지사항' if board_type == 'notice' else '학습자료'

    return render(request, 'board/detail.html', {
        'post':       post,
        'comments':   comments,
        'board_type': board_type,
        'board_name': board_name,
        'active_tab': board_type,
    })


# ── 글쓰기 (교사만) ──────────────────────────────────────────────────
@login_required
@user_passes_test(is_staff)
def board_create(request, board_type):
    board_name = '공지사항' if board_type == 'notice' else '학습자료'

    if request.method == 'POST':
        title     = request.POST.get('title', '').strip()
        content   = request.POST.get('content', '').strip()
        is_notice = request.POST.get('is_notice') == 'on'
        file      = request.FILES.get('file')

        if not title or not content:
            messages.error(request, '제목과 내용을 입력해주세요.')
        elif file and file.size > 10 * 1024 * 1024:
            messages.error(request, '파일 크기는 10MB 이하여야 합니다.')
        else:
            post = Board.objects.create(
                board_type=board_type,
                title=title, content=content,
                author=request.user,
                is_notice=is_notice, file=file,
            )
            messages.success(request, '게시글이 등록되었습니다.')
            list_url = 'board:notice-list' if board_type == 'notice' else 'board:data-list'
            return redirect(list_url)

    return render(request, 'board/form.html', {
        'board_type': board_type,
        'board_name': board_name,
        'action':     'create',
        'active_tab': board_type,
    })


# ── 글수정 (교사만) ──────────────────────────────────────────────────
@login_required
@user_passes_test(is_staff)
def board_edit(request, board_type, pk):
    post       = get_object_or_404(Board, pk=pk, board_type=board_type)
    board_name = '공지사항' if board_type == 'notice' else '학습자료'

    if request.method == 'POST':
        title     = request.POST.get('title', '').strip()
        content   = request.POST.get('content', '').strip()
        is_notice = request.POST.get('is_notice') == 'on'
        file      = request.FILES.get('file')

        if not title or not content:
            messages.error(request, '제목과 내용을 입력해주세요.')
        elif file and file.size > 10 * 1024 * 1024:
            messages.error(request, '파일 크기는 10MB 이하여야 합니다.')
        else:
            post.title     = title
            post.content   = content
            post.is_notice = is_notice
            if file:
                post.file = file
            post.save()
            messages.success(request, '게시글이 수정되었습니다.')
            detail_url = 'board:notice-detail' if board_type == 'notice' else 'board:data-detail'
            return redirect(detail_url, pk=post.pk)

    return render(request, 'board/form.html', {
        'post':       post,
        'board_type': board_type,
        'board_name': board_name,
        'action':     'edit',
        'active_tab': board_type,
    })


# ── 글삭제 (교사만) ──────────────────────────────────────────────────
@login_required
@user_passes_test(is_staff)
def board_delete(request, board_type, pk):
    post = get_object_or_404(Board, pk=pk, board_type=board_type)

    if request.method == 'POST':
        post.delete()
        messages.success(request, '게시글이 삭제되었습니다.')
        list_url = 'board:notice-list' if board_type == 'notice' else 'board:data-list'
        return redirect(list_url)

    return redirect('board:notice-detail' if board_type == 'notice' else 'board:data-detail', pk=pk)


# ── 댓글 등록 (로그인 필요) ──────────────────────────────────────────
@login_required
def comment_add(request, board_type, pk):
    post = get_object_or_404(Board, pk=pk, board_type=board_type)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Comment.objects.create(post=post, author=request.user, content=content)
            messages.success(request, '댓글이 등록되었습니다.')

    detail_url = 'board:notice-detail' if board_type == 'notice' else 'board:data-detail'
    return redirect(detail_url, pk=pk)


# ── 댓글 삭제 (본인 또는 교사) ───────────────────────────────────────
@login_required
def comment_delete(request, board_type, pk, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)

    if comment.author != request.user and not request.user.is_staff:
        messages.error(request, '삭제 권한이 없습니다.')
    elif request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')

    detail_url = 'board:notice-detail' if board_type == 'notice' else 'board:data-detail'
    return redirect(detail_url, pk=pk)


# ── 캘린더 ──────────────────────────────────────────────────────────
def calendar_view(request):
    if not request.user.is_authenticated:
        return redirect('accounts:login')

    today = date.today()
    year  = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    # 월 범위 보정
    if month < 1:
        year -= 1; month = 12
    elif month > 12:
        year += 1; month = 1

    posts = Board.objects.filter(created_at__year=year, created_at__month=month)

    posts_by_day = {}
    for post in posts:
        d = post.created_at.day
        posts_by_day.setdefault(d, []).append(post)

    # 템플릿 친화적 구조로 변환
    calendar_data = []
    for week in cal_module.monthcalendar(year, month):
        week_data = []
        for d in week:
            week_data.append({'day': d, 'posts': posts_by_day.get(d, []) if d else []})
        calendar_data.append(week_data)

    month_names = ['', '1월', '2월', '3월', '4월', '5월', '6월',
                   '7월', '8월', '9월', '10월', '11월', '12월']

    prev_month = month - 1 if month > 1 else 12
    prev_year  = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year  = year if month < 12 else year + 1

    return render(request, 'calendar/calendar.html', {
        'year':          year,
        'month':         month,
        'month_name':    f'{year}년 {month_names[month]}',
        'calendar_data': calendar_data,
        'today':         today,
        'prev_year':     prev_year,
        'prev_month':    prev_month,
        'next_year':     next_year,
        'next_month':    next_month,
        'active_tab':    'calendar',
    })


# ── KWML Lab ────────────────────────────────────────────────────────
def kwml_view(request):
    REPO      = 'kokofirst77/KWML'
    API       = f'https://api.github.com/repos/{REPO}'
    HDR       = {'Accept': 'application/vnd.github.v3+json', 'User-Agent': 'Django-Classroom'}
    PAGES_URL = 'https://kokofirst77.github.io/KWML'

    PAGE_META = {
        'home.js':      ('🏠', '홈',       '메인 화면'),
        'login.js':     ('🔐', '로그인',   '사용자 인증'),
        'dashboard.js': ('📊', '대시보드', '전체 기능 개요'),
        'k-page.js':    ('🔑', 'K 페이지', 'KWML - K'),
        'w-page.js':    ('🌐', 'W 페이지', 'KWML - W'),
        'm-page.js':    ('🔮', 'M 페이지', 'KWML - M'),
        'l-page.js':    ('💡', 'L 페이지', 'KWML - L'),
    }
    COMP_META = {
        'navbar.js':    ('🧭', '네비게이션 바', '공통 메뉴 컴포넌트'),
        'wordcloud.js': ('☁️', '워드 클라우드', '키워드 시각화'),
    }

    repo_info   = {}
    readme_html = ''
    commits     = []
    pages       = []
    components  = []
    api_files   = []
    error       = False

    try:
        r_repo = requests.get(API, headers=HDR, timeout=6)
        if r_repo.ok:
            repo_info = r_repo.json()

        r_readme = requests.get(f'{API}/readme', headers=HDR, timeout=6)
        if r_readme.ok:
            raw = base64.b64decode(r_readme.json()['content']).decode('utf-8')
            readme_html = md_lib.markdown(raw, extensions=['fenced_code', 'tables', 'nl2br'])

        r_commits = requests.get(f'{API}/commits?per_page=10', headers=HDR, timeout=6)
        if r_commits.ok:
            commits = r_commits.json()

        r_pages = requests.get(f'{API}/contents/pages', headers=HDR, timeout=6)
        if r_pages.ok:
            for f in r_pages.json():
                meta = PAGE_META.get(f['name'], ('📄', f['name'].replace('.js', ''), ''))
                pages.append({'name': f['name'], 'icon': meta[0],
                              'label': meta[1], 'desc': meta[2],
                              'html_url': f['html_url']})

        r_comp = requests.get(f'{API}/contents/components', headers=HDR, timeout=6)
        if r_comp.ok:
            for f in r_comp.json():
                meta = COMP_META.get(f['name'], ('🧩', f['name'].replace('.js', ''), ''))
                components.append({'name': f['name'], 'icon': meta[0],
                                   'label': meta[1], 'desc': meta[2],
                                   'html_url': f['html_url']})

        r_api = requests.get(f'{API}/contents/api', headers=HDR, timeout=6)
        if r_api.ok:
            api_files = r_api.json()

    except Exception:
        error = True

    return render(request, 'kwml/kwml.html', {
        'repo_info':   repo_info,
        'readme_html': readme_html,
        'commits':     commits,
        'pages':       pages,
        'components':  components,
        'api_files':   api_files,
        'error':       error,
        'active_tab':  'kwml',
        'repo_url':    f'https://github.com/{REPO}',
        'pages_url':   PAGES_URL,
    })
