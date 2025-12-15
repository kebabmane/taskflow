import {
  Container,
  Header,
  SpaceBetween,
  Cards,
  Box,
  Link,
} from '@cloudscape-design/components';
import { useNavigate } from 'react-router-dom';
import { useTasks } from '../api/tasks';
import { StatusBadge } from '../components/common/StatusBadge';
import { OutstandingTasksSummary } from '../components/dashboard/OutstandingTasksSummary';

export function Dashboard() {
  const navigate = useNavigate();
  const { data: taskList, isLoading } = useTasks();

  const tasks = taskList?.tasks || [];
  const todoCount = tasks.filter((t) => t.status === 'todo').length;
  const inProgressCount = tasks.filter((t) => t.status === 'in_progress').length;
  const completedCount = tasks.filter((t) => t.status === 'completed').length;

  const upcomingTasks = tasks
    .filter((t) => t.due_date && t.status !== 'completed')
    .sort((a, b) => new Date(a.due_date!).getTime() - new Date(b.due_date!).getTime())
    .slice(0, 5);

  return (
    <SpaceBetween size="l">
      <Header variant="h1">Dashboard</Header>

      <Cards
        cardDefinition={{
          header: (item) => item.title,
          sections: [
            {
              id: 'value',
              content: (item) => (
                <Box fontSize="display-l" fontWeight="bold">
                  {item.value}
                </Box>
              ),
            },
          ],
        }}
        items={[
          { title: 'To Do', value: todoCount },
          { title: 'In Progress', value: inProgressCount },
          { title: 'Completed', value: completedCount },
          { title: 'Total', value: tasks.length },
        ]}
        loading={isLoading}
        loadingText="Loading dashboard..."
      />

      <OutstandingTasksSummary tasks={tasks} loading={isLoading} />

      <Container
        header={
          <Header
            actions={
              <Link onFollow={() => navigate('/tasks')}>View all tasks</Link>
            }
          >
            Upcoming Tasks
          </Header>
        }
      >
        {upcomingTasks.length === 0 ? (
          <Box textAlign="center" padding="l">
            No upcoming tasks with due dates
          </Box>
        ) : (
          <SpaceBetween size="s">
            {upcomingTasks.map((task) => (
              <Box
                key={task.task_id}
                padding="s"
                variant="div"
              >
                <SpaceBetween direction="horizontal" size="s">
                  <Link onFollow={() => navigate(`/tasks/${task.task_id}`)}>
                    {task.title}
                  </Link>
                  <StatusBadge status={task.status} />
                  <Box color="text-status-inactive">
                    Due: {new Date(task.due_date!).toLocaleDateString()}
                  </Box>
                </SpaceBetween>
              </Box>
            ))}
          </SpaceBetween>
        )}
      </Container>
    </SpaceBetween>
  );
}
