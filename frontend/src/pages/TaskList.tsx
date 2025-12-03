import { useState } from 'react';
import { SpaceBetween, Modal, Header } from '@cloudscape-design/components';
import { useTasks, useCreateTask } from '../api/tasks';
import { TaskTable } from '../components/tasks/TaskTable';
import { TaskForm } from '../components/tasks/TaskForm';
import type { TaskCreate } from '../api/types';

export function TaskList() {
  const { data: taskList, isLoading } = useTasks();
  const createTask = useCreateTask();
  const [showCreateModal, setShowCreateModal] = useState(false);

  const handleCreateTask = (data: TaskCreate) => {
    createTask.mutate(data, {
      onSuccess: () => {
        setShowCreateModal(false);
      },
    });
  };

  return (
    <SpaceBetween size="l">
      <TaskTable
        tasks={taskList?.tasks || []}
        loading={isLoading}
        onCreateTask={() => setShowCreateModal(true)}
      />

      <Modal
        visible={showCreateModal}
        onDismiss={() => setShowCreateModal(false)}
        header={<Header>Create Task</Header>}
      >
        <TaskForm
          onSubmit={handleCreateTask}
          onCancel={() => setShowCreateModal(false)}
          isLoading={createTask.isPending}
        />
      </Modal>
    </SpaceBetween>
  );
}
