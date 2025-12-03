import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiClient } from './client';
import type { UserPreferences, UserPreferencesUpdate, UserProfile } from './types';

const USER_KEY = ['user'];
const PREFERENCES_KEY = ['preferences'];

export function useUserProfile() {
  return useQuery({
    queryKey: [...USER_KEY, 'profile'],
    queryFn: () => apiClient.get<UserProfile>('/user/profile'),
  });
}

export function useUserPreferences() {
  return useQuery({
    queryKey: PREFERENCES_KEY,
    queryFn: () => apiClient.get<UserPreferences>('/user/preferences'),
  });
}

export function useUpdatePreferences() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: UserPreferencesUpdate) =>
      apiClient.put<UserPreferences>('/user/preferences', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: PREFERENCES_KEY });
    },
  });
}
