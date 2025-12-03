import { useState, useEffect } from 'react';
import {
  Container,
  Header,
  SpaceBetween,
  FormField,
  Toggle,
  Select,
  Button,
  Alert,
  type SelectProps,
} from '@cloudscape-design/components';
import { useUserPreferences, useUpdatePreferences } from '../api/user';
import { useAuth } from '../auth/AuthContext';
import type { Theme } from '../api/types';

const themeOptions: SelectProps.Option[] = [
  { value: 'light', label: 'Light' },
  { value: 'dark', label: 'Dark' },
];

export function Settings() {
  const { user } = useAuth();
  const { data: preferences } = useUserPreferences();
  const updatePreferences = useUpdatePreferences();
  const [notifications, setNotifications] = useState(true);
  const [theme, setTheme] = useState<SelectProps.Option | null>(themeOptions[0]);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (preferences) {
      setNotifications(preferences.notification_enabled);
      setTheme(themeOptions.find((t) => t.value === preferences.theme) || themeOptions[0]);
    }
  }, [preferences]);

  const handleSave = () => {
    updatePreferences.mutate(
      {
        notification_enabled: notifications,
        theme: theme?.value as Theme,
      },
      {
        onSuccess: () => {
          setSaveSuccess(true);
          setTimeout(() => setSaveSuccess(false), 3000);
        },
      }
    );
  };

  return (
    <SpaceBetween size="l">
      <Header variant="h1">Settings</Header>

      {saveSuccess && <Alert type="success">Settings saved successfully!</Alert>}

      <Container header={<Header>Account</Header>}>
        <SpaceBetween size="m">
          <FormField label="Email">
            <div>{user?.email}</div>
          </FormField>
          <FormField label="Username">
            <div>{user?.username}</div>
          </FormField>
        </SpaceBetween>
      </Container>

      <Container header={<Header>Preferences</Header>}>
        <SpaceBetween size="m">
          <FormField
            label="Email Notifications"
            description="Receive daily email reminders for tasks due soon"
          >
            <Toggle
              checked={notifications}
              onChange={({ detail }) => setNotifications(detail.checked)}
            />
          </FormField>

          <FormField label="Theme">
            <Select
              selectedOption={theme}
              onChange={({ detail }) => setTheme(detail.selectedOption)}
              options={themeOptions}
            />
          </FormField>

          <Button
            variant="primary"
            onClick={handleSave}
            loading={updatePreferences.isPending}
          >
            Save Changes
          </Button>
        </SpaceBetween>
      </Container>
    </SpaceBetween>
  );
}
