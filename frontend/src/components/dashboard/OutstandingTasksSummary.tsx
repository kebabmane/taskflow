import {
  Container,
  Header,
  PieChart,
  Cards,
  Box,
  ColumnLayout,
  SpaceBetween,
} from '@cloudscape-design/components';
import type { TaskSummary } from '../../api/types';
import {
  getOutstandingSummary,
  getDueDateDistribution,
  getPriorityDistribution,
  getActiveTasks,
} from '../../utils/taskSummary';

interface OutstandingTasksSummaryProps {
  tasks: TaskSummary[];
  loading?: boolean;
}

// Colors matching Cloudscape design tokens
const COLORS = {
  overdue: '#d13212', // Red - error
  dueSoon: '#ff9900', // Orange - warning
  dueLater: '#0972d3', // Blue - info
  noDueDate: '#5f6b7a', // Gray - inactive
  high: '#d13212', // Red
  medium: '#ffcc00', // Yellow
  low: '#037f0c', // Green - success
};

export function OutstandingTasksSummary({
  tasks,
  loading,
}: OutstandingTasksSummaryProps) {
  const activeTasks = getActiveTasks(tasks);
  const summary = getOutstandingSummary(tasks);
  const dueDateDist = getDueDateDistribution(tasks);
  const priorityDist = getPriorityDistribution(tasks);

  const dueDateChartData = [
    {
      title: 'Overdue',
      value: dueDateDist.overdue.length,
      color: COLORS.overdue,
    },
    {
      title: 'Due in 1-3 days',
      value: dueDateDist.dueSoon.length,
      color: COLORS.dueSoon,
    },
    {
      title: 'Due later',
      value: dueDateDist.dueLater.length,
      color: COLORS.dueLater,
    },
    {
      title: 'No due date',
      value: dueDateDist.noDueDate.length,
      color: COLORS.noDueDate,
    },
  ];

  const priorityChartData = [
    { title: 'High', value: priorityDist.high.length, color: COLORS.high },
    { title: 'Medium', value: priorityDist.medium.length, color: COLORS.medium },
    { title: 'Low', value: priorityDist.low.length, color: COLORS.low },
  ];

  const statItems: Array<{
    title: string;
    value: number;
    color?: 'text-status-error' | 'text-status-warning';
  }> = [
    { title: 'Total Outstanding', value: summary.totalOutstanding },
    { title: 'Overdue', value: summary.overdue, color: 'text-status-error' },
    { title: 'Due Soon', value: summary.dueSoon, color: 'text-status-warning' },
    { title: 'High Priority', value: summary.highPriority },
  ];

  const i18nStrings = {
    detailsValue: 'Tasks',
    detailsPercentage: 'Percentage',
    chartAriaRoleDescription: 'pie chart',
    segmentAriaRoleDescription: 'segment',
  };

  return (
    <Container header={<Header variant="h2">Outstanding Tasks Summary</Header>}>
      <SpaceBetween size="l">
        <Cards
          cardDefinition={{
            header: (item) => item.title,
            sections: [
              {
                id: 'value',
                content: (item) => (
                  <Box
                    fontSize="display-l"
                    fontWeight="bold"
                    color={item.color}
                  >
                    {item.value}
                  </Box>
                ),
              },
            ],
          }}
          items={statItems}
          loading={loading}
          loadingText="Loading summary..."
        />

        <ColumnLayout columns={2}>
          <Box>
            <Box variant="h3" padding={{ bottom: 's' }}>
              By Due Date
            </Box>
            <PieChart
              variant="donut"
              size="medium"
              data={dueDateChartData}
              innerMetricValue={String(activeTasks.length)}
              innerMetricDescription="Active tasks"
              hideFilter
              hideLegend={false}
              ariaLabel="Tasks by due date status"
              i18nStrings={i18nStrings}
              empty={
                <Box textAlign="center" color="text-body-secondary">
                  No active tasks
                </Box>
              }
            />
          </Box>

          <Box>
            <Box variant="h3" padding={{ bottom: 's' }}>
              By Priority
            </Box>
            <PieChart
              variant="donut"
              size="medium"
              data={priorityChartData}
              innerMetricValue={String(activeTasks.length)}
              innerMetricDescription="Active tasks"
              hideFilter
              hideLegend={false}
              ariaLabel="Tasks by priority"
              i18nStrings={i18nStrings}
              empty={
                <Box textAlign="center" color="text-body-secondary">
                  No active tasks
                </Box>
              }
            />
          </Box>
        </ColumnLayout>
      </SpaceBetween>
    </Container>
  );
}
