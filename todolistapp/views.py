from django.contrib.auth.decorators import login_required
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TaskForm
from .models import Task


@login_required
def index(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            return redirect("todolistapp:index")
    else:
        form = TaskForm()
    tasks = Task.objects.filter(owner=request.user)
    return render(request, "todolistapp/index.html", {"form": form, "tasks": tasks})


@login_required
def toggle(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    return redirect("todolistapp:index")


@login_required
def delete(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.delete()
    return redirect("todolistapp:index")
