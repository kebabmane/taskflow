import { describe, it, expect } from 'vitest';
import type { TaskSummary } from '../../src/api/types';
import {
  isOverdue,
  isDueSoon,
  getActiveTasks,
  getOutstandingSummary,
  getDueDateDistribution,
  getPriorityDistribution,
} from '../../src/utils/taskSummary';

// Helper to create a task with defaults
function createTask(overrides: Partial<TaskSummary> = {}): TaskSummary {
  return {
    task_id: '1',
    title: 'Test Task',
    status: 'todo',
    priority: 'medium',
    due_date: null,
    attachment_count: 0,
    created_at: '2024-01-01T00:00:00Z',
    ...overrides,
  };
}

// Helper to get date string for N days from now
function daysFromNow(days: number): string {
  const date = new Date();
  date.setDate(date.getDate() + days);
  return date.toISOString();
}

describe('isOverdue', () => {
  it('returns false for task with no due date', () => {
    const task = createTask({ due_date: null });
    expect(isOverdue(task)).toBe(false);
  });

  it('returns true for task due yesterday', () => {
    const task = createTask({ due_date: daysFromNow(-1) });
    expect(isOverdue(task)).toBe(true);
  });

  it('returns true for task due a week ago', () => {
    const task = createTask({ due_date: daysFromNow(-7) });
    expect(isOverdue(task)).toBe(true);
  });

  it('returns false for task due today', () => {
    const task = createTask({ due_date: daysFromNow(0) });
    expect(isOverdue(task)).toBe(false);
  });

  it('returns false for task due tomorrow', () => {
    const task = createTask({ due_date: daysFromNow(1) });
    expect(isOverdue(task)).toBe(false);
  });

  it('returns false for task due in the future', () => {
    const task = createTask({ due_date: daysFromNow(30) });
    expect(isOverdue(task)).toBe(false);
  });
});

describe('isDueSoon', () => {
  it('returns false for task with no due date', () => {
    const task = createTask({ due_date: null });
    expect(isDueSoon(task)).toBe(false);
  });

  it('returns false for overdue task', () => {
    const task = createTask({ due_date: daysFromNow(-1) });
    expect(isDueSoon(task)).toBe(false);
  });

  it('returns true for task due today', () => {
    const task = createTask({ due_date: daysFromNow(0) });
    expect(isDueSoon(task)).toBe(true);
  });

  it('returns true for task due tomorrow', () => {
    const task = createTask({ due_date: daysFromNow(1) });
    expect(isDueSoon(task)).toBe(true);
  });

  it('returns true for task due in 3 days (default)', () => {
    const task = createTask({ due_date: daysFromNow(3) });
    expect(isDueSoon(task)).toBe(true);
  });

  it('returns false for task due in 4 days (default window is 3)', () => {
    const task = createTask({ due_date: daysFromNow(4) });
    expect(isDueSoon(task)).toBe(false);
  });

  it('respects custom days parameter', () => {
    const task = createTask({ due_date: daysFromNow(5) });
    expect(isDueSoon(task, 5)).toBe(true);
    expect(isDueSoon(task, 4)).toBe(false);
  });
});

describe('getActiveTasks', () => {
  it('filters out completed tasks', () => {
    const tasks = [
      createTask({ task_id: '1', status: 'todo' }),
      createTask({ task_id: '2', status: 'in_progress' }),
      createTask({ task_id: '3', status: 'completed' }),
    ];
    const active = getActiveTasks(tasks);
    expect(active).toHaveLength(2);
    expect(active.map((t) => t.task_id)).toEqual(['1', '2']);
  });

  it('returns empty array when all tasks are completed', () => {
    const tasks = [
      createTask({ task_id: '1', status: 'completed' }),
      createTask({ task_id: '2', status: 'completed' }),
    ];
    expect(getActiveTasks(tasks)).toHaveLength(0);
  });

  it('returns all tasks when none are completed', () => {
    const tasks = [
      createTask({ task_id: '1', status: 'todo' }),
      createTask({ task_id: '2', status: 'in_progress' }),
    ];
    expect(getActiveTasks(tasks)).toHaveLength(2);
  });
});

describe('getOutstandingSummary', () => {
  it('returns zeros for empty task list', () => {
    const summary = getOutstandingSummary([]);
    expect(summary).toEqual({
      totalOutstanding: 0,
      overdue: 0,
      dueSoon: 0,
      highPriority: 0,
    });
  });

  it('counts overdue tasks correctly', () => {
    const tasks = [
      createTask({ due_date: daysFromNow(-1) }),
      createTask({ due_date: daysFromNow(-2) }),
      createTask({ due_date: daysFromNow(10) }),
    ];
    const summary = getOutstandingSummary(tasks);
    expect(summary.overdue).toBe(2);
  });

  it('counts due soon tasks correctly', () => {
    const tasks = [
      createTask({ due_date: daysFromNow(0) }),
      createTask({ due_date: daysFromNow(1) }),
      createTask({ due_date: daysFromNow(3) }),
      createTask({ due_date: daysFromNow(10) }),
    ];
    const summary = getOutstandingSummary(tasks);
    expect(summary.dueSoon).toBe(3);
  });

  it('counts high priority tasks correctly', () => {
    const tasks = [
      createTask({ priority: 'high' }),
      createTask({ priority: 'high' }),
      createTask({ priority: 'medium' }),
      createTask({ priority: 'low' }),
    ];
    const summary = getOutstandingSummary(tasks);
    expect(summary.highPriority).toBe(2);
  });

  it('calculates total outstanding as overdue + due soon', () => {
    const tasks = [
      createTask({ due_date: daysFromNow(-1) }), // overdue
      createTask({ due_date: daysFromNow(1) }), // due soon
      createTask({ due_date: daysFromNow(2) }), // due soon
      createTask({ due_date: daysFromNow(10) }), // due later
    ];
    const summary = getOutstandingSummary(tasks);
    expect(summary.totalOutstanding).toBe(3); // 1 overdue + 2 due soon
  });

  it('excludes completed tasks from all counts', () => {
    const tasks = [
      createTask({ due_date: daysFromNow(-1), status: 'completed' }),
      createTask({ priority: 'high', status: 'completed' }),
      createTask({ due_date: daysFromNow(1), status: 'todo' }),
    ];
    const summary = getOutstandingSummary(tasks);
    expect(summary.overdue).toBe(0);
    expect(summary.dueSoon).toBe(1);
    expect(summary.highPriority).toBe(0);
  });
});

describe('getDueDateDistribution', () => {
  it('returns empty arrays for empty task list', () => {
    const dist = getDueDateDistribution([]);
    expect(dist.overdue).toHaveLength(0);
    expect(dist.dueSoon).toHaveLength(0);
    expect(dist.dueLater).toHaveLength(0);
    expect(dist.noDueDate).toHaveLength(0);
  });

  it('categorizes tasks correctly', () => {
    const tasks = [
      createTask({ task_id: '1', due_date: daysFromNow(-1) }), // overdue
      createTask({ task_id: '2', due_date: daysFromNow(1) }), // due soon
      createTask({ task_id: '3', due_date: daysFromNow(10) }), // due later
      createTask({ task_id: '4', due_date: null }), // no due date
    ];
    const dist = getDueDateDistribution(tasks);
    expect(dist.overdue.map((t) => t.task_id)).toEqual(['1']);
    expect(dist.dueSoon.map((t) => t.task_id)).toEqual(['2']);
    expect(dist.dueLater.map((t) => t.task_id)).toEqual(['3']);
    expect(dist.noDueDate.map((t) => t.task_id)).toEqual(['4']);
  });

  it('excludes completed tasks', () => {
    const tasks = [
      createTask({ task_id: '1', due_date: daysFromNow(-1), status: 'completed' }),
      createTask({ task_id: '2', due_date: daysFromNow(-1), status: 'todo' }),
    ];
    const dist = getDueDateDistribution(tasks);
    expect(dist.overdue).toHaveLength(1);
    expect(dist.overdue[0].task_id).toBe('2');
  });
});

describe('getPriorityDistribution', () => {
  it('returns empty arrays for empty task list', () => {
    const dist = getPriorityDistribution([]);
    expect(dist.high).toHaveLength(0);
    expect(dist.medium).toHaveLength(0);
    expect(dist.low).toHaveLength(0);
  });

  it('categorizes tasks by priority correctly', () => {
    const tasks = [
      createTask({ task_id: '1', priority: 'high' }),
      createTask({ task_id: '2', priority: 'high' }),
      createTask({ task_id: '3', priority: 'medium' }),
      createTask({ task_id: '4', priority: 'low' }),
      createTask({ task_id: '5', priority: 'low' }),
      createTask({ task_id: '6', priority: 'low' }),
    ];
    const dist = getPriorityDistribution(tasks);
    expect(dist.high).toHaveLength(2);
    expect(dist.medium).toHaveLength(1);
    expect(dist.low).toHaveLength(3);
  });

  it('excludes completed tasks', () => {
    const tasks = [
      createTask({ task_id: '1', priority: 'high', status: 'completed' }),
      createTask({ task_id: '2', priority: 'high', status: 'todo' }),
    ];
    const dist = getPriorityDistribution(tasks);
    expect(dist.high).toHaveLength(1);
    expect(dist.high[0].task_id).toBe('2');
  });
});
