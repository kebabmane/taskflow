import {
  Table,
  Box,
  SpaceBetween,
  Button,
  Header,
  Pagination,
  TextFilter,
  type TableProps,
} from '@cloudscape-design/components';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import type { TaskSummary } from '../../api/types';
import { StatusBadge, PriorityBadge } from '../common/StatusBadge';

interface TaskTableProps {
  tasks: TaskSummary[];
  loading?: boolean;
  onCreateTask: () => void;
}

export function TaskTable({ tasks, loading, onCreateTask }: TaskTableProps) {
  const navigate = useNavigate();
  const [filterText, setFilterText] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  const filteredTasks = tasks.filter(
    (task) =>
      task.title.toLowerCase().includes(filterText.toLowerCase())
  );

  const paginatedTasks = filteredTasks.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  const columnDefinitions: TableProps.ColumnDefinition<TaskSummary>[] = [
    {
      id: 'title',
      header: 'Title',
      cell: (item) => item.title,
      sortingField: 'title',
    },
    {
      id: 'status',
      header: 'Status',
      cell: (item) => <StatusBadge status={item.status} />,
      sortingField: 'status',
    },
    {
      id: 'priority',
      header: 'Priority',
      cell: (item) => <PriorityBadge priority={item.priority} />,
      sortingField: 'priority',
    },
    {
      id: 'dueDate',
      header: 'Due Date',
      cell: (item) =>
        item.due_date
          ? new Date(item.due_date).toLocaleDateString()
          : '-',
      sortingField: 'due_date',
    },
    {
      id: 'attachments',
      header: 'Attachments',
      cell: (item) => item.attachment_count || 0,
    },
    {
      id: 'createdAt',
      header: 'Created',
      cell: (item) => new Date(item.created_at).toLocaleDateString(),
      sortingField: 'created_at',
    },
  ];

  return (
    <Table
      columnDefinitions={columnDefinitions}
      items={paginatedTasks}
      loading={loading}
      loadingText="Loading tasks..."
      selectionType="single"
      onSelectionChange={({ detail }) => {
        const selected = detail.selectedItems[0];
        if (selected) {
          navigate(`/tasks/${selected.task_id}`);
        }
      }}
      header={
        <Header
          counter={`(${filteredTasks.length})`}
          actions={
            <Button variant="primary" onClick={onCreateTask}>
              Create Task
            </Button>
          }
        >
          Tasks
        </Header>
      }
      filter={
        <TextFilter
          filteringText={filterText}
          filteringPlaceholder="Find tasks"
          onChange={({ detail }) => setFilterText(detail.filteringText)}
        />
      }
      pagination={
        <Pagination
          currentPageIndex={currentPage}
          pagesCount={Math.ceil(filteredTasks.length / pageSize)}
          onChange={({ detail }) => setCurrentPage(detail.currentPageIndex)}
        />
      }
      empty={
        <Box textAlign="center" color="inherit">
          <SpaceBetween size="m">
            <b>No tasks</b>
            <Button onClick={onCreateTask}>Create your first task</Button>
          </SpaceBetween>
        </Box>
      }
    />
  );
}
