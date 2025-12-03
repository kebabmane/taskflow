import { useState } from 'react';
import {
  Form,
  SpaceBetween,
  Button,
  FormField,
  Input,
  Textarea,
  Select,
  DatePicker,
  type SelectProps,
} from '@cloudscape-design/components';
import type { TaskCreate, TaskPriority } from '../../api/types';

interface TaskFormProps {
  onSubmit: (data: TaskCreate) => void;
  onCancel: () => void;
  isLoading?: boolean;
  initialValues?: Partial<TaskCreate>;
}

const priorityOptions: SelectProps.Option[] = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
];

export function TaskForm({
  onSubmit,
  onCancel,
  isLoading,
  initialValues,
}: TaskFormProps) {
  const [title, setTitle] = useState(initialValues?.title || '');
  const [description, setDescription] = useState(initialValues?.description || '');
  const [priority, setPriority] = useState<SelectProps.Option | null>(
    priorityOptions.find((p) => p.value === initialValues?.priority) || priorityOptions[1]
  );
  const [dueDate, setDueDate] = useState(initialValues?.due_date?.split('T')[0] || '');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      title,
      description: description || undefined,
      priority: (priority?.value as TaskPriority) || 'medium',
      due_date: dueDate ? new Date(dueDate).toISOString() : undefined,
    });
  };

  return (
    <form onSubmit={handleSubmit}>
      <Form
        actions={
          <SpaceBetween direction="horizontal" size="xs">
            <Button formAction="none" variant="link" onClick={onCancel}>
              Cancel
            </Button>
            <Button variant="primary" loading={isLoading}>
              Save
            </Button>
          </SpaceBetween>
        }
      >
        <SpaceBetween size="l">
          <FormField label="Title" constraintText="Required">
            <Input
              value={title}
              onChange={({ detail }) => setTitle(detail.value)}
              placeholder="Enter task title"
            />
          </FormField>

          <FormField label="Description">
            <Textarea
              value={description}
              onChange={({ detail }) => setDescription(detail.value)}
              placeholder="Enter task description"
              rows={4}
            />
          </FormField>

          <FormField label="Priority">
            <Select
              selectedOption={priority}
              onChange={({ detail }) => setPriority(detail.selectedOption)}
              options={priorityOptions}
            />
          </FormField>

          <FormField label="Due Date">
            <DatePicker
              value={dueDate}
              onChange={({ detail }) => setDueDate(detail.value)}
              placeholder="YYYY/MM/DD"
            />
          </FormField>
        </SpaceBetween>
      </Form>
    </form>
  );
}
