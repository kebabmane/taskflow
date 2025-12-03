import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Header,
  SpaceBetween,
  Button,
  Box,
  ColumnLayout,
  Modal,
  Alert,
  Select,
  type SelectProps,
} from '@cloudscape-design/components';
import { useTask, useUpdateTask, useDeleteTask, useUpdateTaskStatus } from '../api/tasks';
import { TaskForm } from '../components/tasks/TaskForm';
import { StatusBadge, PriorityBadge } from '../components/common/StatusBadge';
import type { TaskUpdate, TaskStatus } from '../api/types';

const statusOptions: SelectProps.Option[] = [
  { value: 'todo', label: 'To Do' },
  { value: 'in_progress', label: 'In Progress' },
  { value: 'completed', label: 'Completed' },
];

export function TaskDetail() {
  const { taskId } = useParams<{ taskId: string }>();
  const navigate = useNavigate();
  const { data: task, isLoading, error } = useTask(taskId || '');
  const updateTask = useUpdateTask();
  const deleteTask = useDeleteTask();
  const updateStatus = useUpdateTaskStatus();
  const [showEditModal, setShowEditModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);

  if (isLoading) {
    return <Box>Loading...</Box>;
  }

  if (error || !task) {
    return (
      <Alert type="error">
        Task not found or an error occurred.
      </Alert>
    );
  }

  const handleUpdate = (data: TaskUpdate) => {
    updateTask.mutate(
      { taskId: task.task_id, data },
      {
        onSuccess: () => {
          setShowEditModal(false);
        },
      }
    );
  };

  const handleDelete = () => {
    deleteTask.mutate(task.task_id, {
      onSuccess: () => {
        navigate('/tasks');
      },
    });
  };

  const handleStatusChange = (status: TaskStatus) => {
    updateStatus.mutate({ taskId: task.task_id, status });
  };

  return (
    <SpaceBetween size="l">
      <Container
        header={
          <Header
            variant="h1"
            actions={
              <SpaceBetween direction="horizontal" size="xs">
                <Button onClick={() => setShowEditModal(true)}>Edit</Button>
                <Button onClick={() => setShowDeleteModal(true)}>Delete</Button>
              </SpaceBetween>
            }
          >
            {task.title}
          </Header>
        }
      >
        <ColumnLayout columns={2} variant="text-grid">
          <SpaceBetween size="l">
            <div>
              <Box variant="awsui-key-label">Status</Box>
              <SpaceBetween direction="horizontal" size="xs">
                <StatusBadge status={task.status} />
                <Select
                  selectedOption={statusOptions.find((o) => o.value === task.status) || null}
                  onChange={({ detail }) =>
                    handleStatusChange(detail.selectedOption.value as TaskStatus)
                  }
                  options={statusOptions}
                  expandToViewport
                />
              </SpaceBetween>
            </div>
            <div>
              <Box variant="awsui-key-label">Priority</Box>
              <PriorityBadge priority={task.priority} />
            </div>
            <div>
              <Box variant="awsui-key-label">Description</Box>
              <Box>{task.description || 'No description'}</Box>
            </div>
          </SpaceBetween>
          <SpaceBetween size="l">
            <div>
              <Box variant="awsui-key-label">Due Date</Box>
              <Box>
                {task.due_date
                  ? new Date(task.due_date).toLocaleDateString()
                  : 'No due date'}
              </Box>
            </div>
            <div>
              <Box variant="awsui-key-label">Created</Box>
              <Box>{new Date(task.created_at).toLocaleString()}</Box>
            </div>
            <div>
              <Box variant="awsui-key-label">Last Updated</Box>
              <Box>{new Date(task.updated_at).toLocaleString()}</Box>
            </div>
            {task.completed_at && (
              <div>
                <Box variant="awsui-key-label">Completed</Box>
                <Box>{new Date(task.completed_at).toLocaleString()}</Box>
              </div>
            )}
          </SpaceBetween>
        </ColumnLayout>
      </Container>

      <Container header={<Header>Attachments ({task.attachments.length})</Header>}>
        {task.attachments.length === 0 ? (
          <Box textAlign="center" padding="l">
            No attachments
          </Box>
        ) : (
          <SpaceBetween size="s">
            {task.attachments.map((att) => (
              <Box key={att.attachment_id}>
                {att.filename} ({Math.round(att.size_bytes / 1024)} KB)
              </Box>
            ))}
          </SpaceBetween>
        )}
      </Container>

      <Modal
        visible={showEditModal}
        onDismiss={() => setShowEditModal(false)}
        header={<Header>Edit Task</Header>}
      >
        <TaskForm
          onSubmit={handleUpdate}
          onCancel={() => setShowEditModal(false)}
          isLoading={updateTask.isPending}
          initialValues={{
            title: task.title,
            description: task.description || undefined,
            priority: task.priority,
            due_date: task.due_date || undefined,
          }}
        />
      </Modal>

      <Modal
        visible={showDeleteModal}
        onDismiss={() => setShowDeleteModal(false)}
        header={<Header>Delete Task</Header>}
        footer={
          <Box float="right">
            <SpaceBetween direction="horizontal" size="xs">
              <Button onClick={() => setShowDeleteModal(false)}>Cancel</Button>
              <Button
                variant="primary"
                onClick={handleDelete}
                loading={deleteTask.isPending}
              >
                Delete
              </Button>
            </SpaceBetween>
          </Box>
        }
      >
        Are you sure you want to delete "{task.title}"? This action cannot be undone.
      </Modal>
    </SpaceBetween>
  );
}
