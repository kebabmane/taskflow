import { useState } from 'react';
import {
  Container,
  Header,
  SpaceBetween,
  Form,
  FormField,
  Input,
  Button,
  Alert,
  Tabs,
} from '@cloudscape-design/components';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

export function Login() {
  const navigate = useNavigate();
  const { login, register, confirmRegistration } = useAuth();
  const [activeTab, setActiveTab] = useState('signin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [confirmCode, setConfirmCode] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [needsConfirmation, setNeedsConfirmation] = useState(false);

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await login(email, password);
      navigate('/');
    } catch (err: any) {
      setError(err.message || 'Failed to sign in');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSignUp = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const result = await register(email, password, name);
      if (result.needsConfirmation) {
        setNeedsConfirmation(true);
      } else {
        navigate('/');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to sign up');
    } finally {
      setIsLoading(false);
    }
  };

  const handleConfirm = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await confirmRegistration(email, confirmCode);
      await login(email, password);
      navigate('/');
    } catch (err: any) {
      setError(err.message || 'Failed to confirm registration');
    } finally {
      setIsLoading(false);
    }
  };

  if (needsConfirmation) {
    return (
      <div style={{ maxWidth: 400, margin: '100px auto' }}>
        <Container header={<Header variant="h1">Confirm Your Email</Header>}>
          <form onSubmit={handleConfirm}>
            <Form
              actions={
                <Button variant="primary" loading={isLoading}>
                  Confirm
                </Button>
              }
            >
              <SpaceBetween size="l">
                {error && <Alert type="error">{error}</Alert>}
                <p>We sent a confirmation code to {email}</p>
                <FormField label="Confirmation Code">
                  <Input
                    value={confirmCode}
                    onChange={({ detail }) => setConfirmCode(detail.value)}
                    placeholder="Enter code"
                  />
                </FormField>
              </SpaceBetween>
            </Form>
          </form>
        </Container>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 400, margin: '100px auto' }}>
      <Container header={<Header variant="h1">TaskFlow</Header>}>
        <Tabs
          activeTabId={activeTab}
          onChange={({ detail }) => {
            setActiveTab(detail.activeTabId);
            setError('');
          }}
          tabs={[
            {
              id: 'signin',
              label: 'Sign In',
              content: (
                <form onSubmit={handleSignIn}>
                  <Form
                    actions={
                      <Button variant="primary" loading={isLoading}>
                        Sign In
                      </Button>
                    }
                  >
                    <SpaceBetween size="l">
                      {error && <Alert type="error">{error}</Alert>}
                      <FormField label="Email">
                        <Input
                          type="email"
                          value={email}
                          onChange={({ detail }) => setEmail(detail.value)}
                          placeholder="Enter your email"
                        />
                      </FormField>
                      <FormField label="Password">
                        <Input
                          type="password"
                          value={password}
                          onChange={({ detail }) => setPassword(detail.value)}
                          placeholder="Enter your password"
                        />
                      </FormField>
                    </SpaceBetween>
                  </Form>
                </form>
              ),
            },
            {
              id: 'signup',
              label: 'Sign Up',
              content: (
                <form onSubmit={handleSignUp}>
                  <Form
                    actions={
                      <Button variant="primary" loading={isLoading}>
                        Sign Up
                      </Button>
                    }
                  >
                    <SpaceBetween size="l">
                      {error && <Alert type="error">{error}</Alert>}
                      <FormField label="Name">
                        <Input
                          value={name}
                          onChange={({ detail }) => setName(detail.value)}
                          placeholder="Enter your name"
                        />
                      </FormField>
                      <FormField label="Email">
                        <Input
                          type="email"
                          value={email}
                          onChange={({ detail }) => setEmail(detail.value)}
                          placeholder="Enter your email"
                        />
                      </FormField>
                      <FormField label="Password">
                        <Input
                          type="password"
                          value={password}
                          onChange={({ detail }) => setPassword(detail.value)}
                          placeholder="Enter your password"
                        />
                      </FormField>
                    </SpaceBetween>
                  </Form>
                </form>
              ),
            },
          ]}
        />
      </Container>
    </div>
  );
}
