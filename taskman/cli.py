#!/usr/bin/env python3
"""
Simple Task Manager CLI
"""
import json
import os
from pathlib import Path
import click

# File to store tasks
TASKS_FILE = Path.home() / ".taskman" / "tasks.json"

def ensure_tasks_file():
    """Create tasks file and directory if they don't exist"""
    TASKS_FILE.parent.mkdir(exist_ok=True)
    if not TASKS_FILE.exists():
        TASKS_FILE.write_text('[]')

def load_tasks():
    """Load tasks from JSON file"""
    ensure_tasks_file()
    try:
        return json.loads(TASKS_FILE.read_text())
    except json.JSONDecodeError:
        return []

def save_tasks(tasks):
    """Save tasks to JSON file"""
    ensure_tasks_file()
    TASKS_FILE.write_text(json.dumps(tasks, indent=2))

@click.group()
def cli():
    """TaskMan - Simple Task Manager"""
    pass

@cli.command()
@click.argument('task_description')
def add(task_description):
    """Add a new task"""
    tasks = load_tasks()
    
    new_task = {
        'id': len(tasks) + 1,
        'description': task_description,
        'completed': False
    }
    
    tasks.append(new_task)
    save_tasks(tasks)
    click.echo(f"✅ Added task: {task_description}")

@cli.command()
def list():
    """List all tasks"""
    tasks = load_tasks()
    
    if not tasks:
        click.echo("No tasks found. Add one with 'taskman add \"Your task\"'")
        return
    
    click.echo("\nYour Tasks:")
    click.echo("-" * 40)
    
    for task in tasks:
        status = "✓" if task['completed'] else " "
        click.echo(f"{task['id']}. [{status}] {task['description']}")
    
    click.echo("-" * 40)

@cli.command()
@click.argument('task_id', type=int)
def complete(task_id):
    """Mark a task as completed"""
    tasks = load_tasks()
    
    for task in tasks:
        if task['id'] == task_id:
            task['completed'] = True
            save_tasks(tasks)
            click.echo(f"✅ Completed task: {task['description']}")
            return
    
    click.echo(f"❌ Task with ID {task_id} not found")

@cli.command()
@click.argument('task_id', type=int)
def delete(task_id):
    """Delete a task"""
    tasks = load_tasks()
    
    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            deleted_task = tasks.pop(i)
            save_tasks(tasks)
            click.echo(f"🗑️  Deleted task: {deleted_task['description']}")
            return
    
    click.echo(f"❌ Task with ID {task_id} not found")

@cli.command()
def stats():
    """Show task statistics"""
    tasks = load_tasks()
    
    total = len(tasks)
    completed = sum(1 for task in tasks if task['completed'])
    pending = total - completed
    
    click.echo("\n📊 Task Statistics:")
    click.echo(f"Total tasks: {total}")
    click.echo(f"Completed: {completed}")
    click.echo(f"Pending: {pending}")
    
    if total > 0:
        progress = (completed / total) * 100
        click.echo(f"Progress: {progress:.1f}%")
    else:
        click.echo("No tasks yet!")

@cli.command()
def clear():
    """Clear all tasks"""
    if click.confirm("Are you sure you want to delete all tasks?"):
        save_tasks([])
        click.echo("✅ All tasks cleared")

if __name__ == '__main__':
    cli()
