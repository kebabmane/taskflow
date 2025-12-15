import type { TaskSummary } from '../api/types';

export interface OutstandingSummary {
  totalOutstanding: number;
  overdue: number;
  dueSoon: number;
  highPriority: number;
}

export interface DueDateDistribution {
  overdue: TaskSummary[];
  dueSoon: TaskSummary[];
  dueLater: TaskSummary[];
  noDueDate: TaskSummary[];
}

export interface PriorityDistribution {
  high: TaskSummary[];
  medium: TaskSummary[];
  low: TaskSummary[];
}

/**
 * Get the start of today (midnight) for consistent date comparisons
 */
function getStartOfToday(): Date {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return today;
}

/**
 * Check if a task is overdue (due date is before today)
 */
export function isOverdue(task: TaskSummary): boolean {
  if (!task.due_date) return false;
  const dueDate = new Date(task.due_date);
  dueDate.setHours(0, 0, 0, 0);
  return dueDate < getStartOfToday();
}

/**
 * Check if a task is due soon (within the specified number of days)
 * @param task The task to check
 * @param days Number of days to consider as "soon" (default: 3)
 */
export function isDueSoon(task: TaskSummary, days: number = 3): boolean {
  if (!task.due_date) return false;

  const dueDate = new Date(task.due_date);
  dueDate.setHours(0, 0, 0, 0);

  const today = getStartOfToday();
  const futureDate = new Date(today);
  futureDate.setDate(futureDate.getDate() + days);

  // Due soon means: today <= dueDate <= today + days
  return dueDate >= today && dueDate <= futureDate;
}

/**
 * Filter tasks to only include non-completed tasks
 */
export function getActiveTasks(tasks: TaskSummary[]): TaskSummary[] {
  return tasks.filter((t) => t.status !== 'completed');
}

/**
 * Get summary counts for outstanding tasks
 */
export function getOutstandingSummary(tasks: TaskSummary[]): OutstandingSummary {
  const activeTasks = getActiveTasks(tasks);

  const overdueTasks = activeTasks.filter(isOverdue);
  const dueSoonTasks = activeTasks.filter((t) => isDueSoon(t, 3));
  const highPriorityTasks = activeTasks.filter((t) => t.priority === 'high');

  return {
    totalOutstanding: overdueTasks.length + dueSoonTasks.length,
    overdue: overdueTasks.length,
    dueSoon: dueSoonTasks.length,
    highPriority: highPriorityTasks.length,
  };
}

/**
 * Categorize tasks by due date status
 */
export function getDueDateDistribution(tasks: TaskSummary[]): DueDateDistribution {
  const activeTasks = getActiveTasks(tasks);

  const overdue: TaskSummary[] = [];
  const dueSoon: TaskSummary[] = [];
  const dueLater: TaskSummary[] = [];
  const noDueDate: TaskSummary[] = [];

  for (const task of activeTasks) {
    if (!task.due_date) {
      noDueDate.push(task);
    } else if (isOverdue(task)) {
      overdue.push(task);
    } else if (isDueSoon(task, 3)) {
      dueSoon.push(task);
    } else {
      dueLater.push(task);
    }
  }

  return { overdue, dueSoon, dueLater, noDueDate };
}

/**
 * Categorize tasks by priority
 */
export function getPriorityDistribution(tasks: TaskSummary[]): PriorityDistribution {
  const activeTasks = getActiveTasks(tasks);

  const high: TaskSummary[] = [];
  const medium: TaskSummary[] = [];
  const low: TaskSummary[] = [];

  for (const task of activeTasks) {
    switch (task.priority) {
      case 'high':
        high.push(task);
        break;
      case 'medium':
        medium.push(task);
        break;
      case 'low':
        low.push(task);
        break;
    }
  }

  return { high, medium, low };
}
