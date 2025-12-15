import { describe, it, expect, beforeAll } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { TaskSummary } from '../../../src/api/types';
import { OutstandingTasksSummary } from '../../../src/components/dashboard/OutstandingTasksSummary';

// Fix ResizeObserver mock to be a proper constructor
beforeAll(() => {
  global.ResizeObserver = class ResizeObserver {
    observe() {}
    unobserve() {}
    disconnect() {}
  };
});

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

describe('OutstandingTasksSummary', () => {
  it('renders the header', () => {
    render(<OutstandingTasksSummary tasks={[]} />);
    expect(screen.getByText('Outstanding Tasks Summary')).toBeInTheDocument();
  });

  it('renders stat card titles', () => {
    render(<OutstandingTasksSummary tasks={[]} />);
    expect(screen.getByText('Total Outstanding')).toBeInTheDocument();
    // "Overdue" appears in both stat card and chart legend, so check for at least one
    expect(screen.getAllByText('Overdue').length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText('Due Soon')).toBeInTheDocument();
    expect(screen.getByText('High Priority')).toBeInTheDocument();
  });

  it('renders chart section titles', () => {
    render(<OutstandingTasksSummary tasks={[]} />);
    expect(screen.getByText('By Due Date')).toBeInTheDocument();
    expect(screen.getByText('By Priority')).toBeInTheDocument();
  });

  it('shows zero counts when no tasks', () => {
    render(<OutstandingTasksSummary tasks={[]} />);
    // All stat cards should show 0
    const zeros = screen.getAllByText('0');
    expect(zeros.length).toBeGreaterThanOrEqual(4);
  });

  it('shows correct overdue count', () => {
    const tasks = [
      createTask({ task_id: '1', due_date: daysFromNow(-1) }),
      createTask({ task_id: '2', due_date: daysFromNow(-2) }),
      createTask({ task_id: '3', due_date: daysFromNow(10) }),
    ];
    render(<OutstandingTasksSummary tasks={tasks} />);
    // Should show 2 overdue tasks (may appear multiple times in stats and charts)
    expect(screen.getAllByText('2').length).toBeGreaterThanOrEqual(1);
  });

  it('shows correct high priority count', () => {
    const tasks = [
      createTask({ task_id: '1', priority: 'high' }),
      createTask({ task_id: '2', priority: 'high' }),
      createTask({ task_id: '3', priority: 'high' }),
      createTask({ task_id: '4', priority: 'medium' }),
    ];
    render(<OutstandingTasksSummary tasks={tasks} />);
    // Should show 3 high priority tasks
    expect(screen.getByText('3')).toBeInTheDocument();
  });

  it('excludes completed tasks from counts', () => {
    const tasks = [
      createTask({ task_id: '1', priority: 'high', status: 'completed' }),
      createTask({ task_id: '2', priority: 'high', status: 'todo' }),
    ];
    render(<OutstandingTasksSummary tasks={tasks} />);
    // Should only count 1 high priority task (excluding completed)
    // "1" may appear multiple times in different places
    expect(screen.getAllByText('1').length).toBeGreaterThanOrEqual(1);
  });

  it('renders loading state', () => {
    render(<OutstandingTasksSummary tasks={[]} loading={true} />);
    expect(screen.getByText('Loading summary...')).toBeInTheDocument();
  });

  it('shows empty state message when no active tasks', () => {
    const tasks = [
      createTask({ task_id: '1', status: 'completed' }),
    ];
    render(<OutstandingTasksSummary tasks={tasks} />);
    // Both charts should show "No active tasks"
    const emptyMessages = screen.getAllByText('No active tasks');
    expect(emptyMessages.length).toBe(2);
  });

  it('calculates total outstanding correctly (overdue + due soon)', () => {
    const tasks = [
      createTask({ task_id: '1', due_date: daysFromNow(-1) }), // overdue
      createTask({ task_id: '2', due_date: daysFromNow(1) }), // due soon
      createTask({ task_id: '3', due_date: daysFromNow(2) }), // due soon
      createTask({ task_id: '4', due_date: daysFromNow(10) }), // due later (not counted)
    ];
    render(<OutstandingTasksSummary tasks={tasks} />);
    // Total outstanding should be 3 (1 overdue + 2 due soon)
    expect(screen.getByText('3')).toBeInTheDocument();
  });
});
