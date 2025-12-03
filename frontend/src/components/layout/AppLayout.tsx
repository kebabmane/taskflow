import type { ReactNode } from 'react';
import {
  AppLayout as CloudscapeAppLayout,
  SideNavigation,
  TopNavigation,
  type SideNavigationProps,
} from '@cloudscape-design/components';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../auth/AuthContext';

interface AppLayoutProps {
  children: ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();

  const navItems: SideNavigationProps.Item[] = [
    { type: 'link', text: 'Dashboard', href: '/' },
    { type: 'link', text: 'Tasks', href: '/tasks' },
    { type: 'divider' },
    { type: 'link', text: 'Settings', href: '/settings' },
  ];

  const handleNavigation = (event: CustomEvent<SideNavigationProps.FollowDetail>) => {
    event.preventDefault();
    navigate(event.detail.href);
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <>
      <TopNavigation
        identity={{
          href: '/',
          title: 'TaskFlow',
          onFollow: (e) => {
            e.preventDefault();
            navigate('/');
          },
        }}
        utilities={[
          {
            type: 'menu-dropdown',
            text: user?.email || 'User',
            iconName: 'user-profile',
            items: [
              { id: 'settings', text: 'Settings' },
              { id: 'signout', text: 'Sign out' },
            ],
            onItemClick: ({ detail }) => {
              if (detail.id === 'signout') {
                handleLogout();
              } else if (detail.id === 'settings') {
                navigate('/settings');
              }
            },
          },
        ]}
      />
      <CloudscapeAppLayout
        navigation={
          <SideNavigation
            header={{ text: 'TaskFlow', href: '/' }}
            items={navItems}
            activeHref={location.pathname}
            onFollow={handleNavigation}
          />
        }
        content={children}
        toolsHide
      />
    </>
  );
}
