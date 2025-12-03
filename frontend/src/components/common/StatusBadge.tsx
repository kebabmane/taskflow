import { Badge } from '@cloudscape-design/components';
import type { TaskStatus, TaskPriority } from '../../api/types';

interface StatusBadgeProps {
  status: TaskStatus;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const statusConfig: Record<TaskStatus, { color: 'blue' | 'green' | 'grey'; text: string }> = {
    todo: { color: 'grey', text: 'To Do' },
    in_progress: { color: 'blue', text: 'In Progress' },
    completed: { color: 'green', text: 'Completed' },
  };

  const config = statusConfig[status];
  return <Badge color={config.color}>{config.text}</Badge>;
}

interface PriorityBadgeProps {
  priority: TaskPriority;
}

export function PriorityBadge({ priority }: PriorityBadgeProps) {
  const priorityConfig: Record<TaskPriority, { color: 'blue' | 'red' | 'grey'; text: string }> = {
    low: { color: 'grey', text: 'Low' },
    medium: { color: 'blue', text: 'Medium' },
    high: { color: 'red', text: 'High' },
  };

  const config = priorityConfig[priority];
  return <Badge color={config.color}>{config.text}</Badge>;
}
