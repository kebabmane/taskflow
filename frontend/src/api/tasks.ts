import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { apiClient } from './client';
import type {
  Task,
  TaskCreate,
  TaskList,
  TaskUpdate,
  TaskStatus,
  UploadUrlRequest,
  UploadUrlResponse,
  ConfirmUploadRequest,
} from './types';

const TASKS_KEY = ['tasks'];

export function useTasks() {
  return useQuery({
    queryKey: TASKS_KEY,
    queryFn: () => apiClient.get<TaskList>('/tasks'),
  });
}

export function useTask(taskId: string) {
  return useQuery({
    queryKey: [...TASKS_KEY, taskId],
    queryFn: () => apiClient.get<Task>(`/tasks/${taskId}`),
    enabled: !!taskId,
  });
}

export function useCreateTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: TaskCreate) => apiClient.post<Task>('/tasks', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: TASKS_KEY });
    },
  });
}

export function useUpdateTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: TaskUpdate }) =>
      apiClient.put<Task>(`/tasks/${taskId}`, data),
    onSuccess: (_, { taskId }) => {
      queryClient.invalidateQueries({ queryKey: TASKS_KEY });
      queryClient.invalidateQueries({ queryKey: [...TASKS_KEY, taskId] });
    },
  });
}

export function useDeleteTask() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (taskId: string) => apiClient.delete(`/tasks/${taskId}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: TASKS_KEY });
    },
  });
}

export function useUpdateTaskStatus() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: TaskStatus }) =>
      apiClient.patch<Task>(`/tasks/${taskId}/status?status_value=${status}`),
    onSuccess: (_, { taskId }) => {
      queryClient.invalidateQueries({ queryKey: TASKS_KEY });
      queryClient.invalidateQueries({ queryKey: [...TASKS_KEY, taskId] });
    },
  });
}

export function useGetUploadUrl() {
  return useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: UploadUrlRequest }) =>
      apiClient.post<UploadUrlResponse>(`/tasks/${taskId}/attachments/upload-url`, data),
  });
}

export function useConfirmUpload() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: ConfirmUploadRequest }) =>
      apiClient.post<Task>(`/tasks/${taskId}/attachments/confirm`, data),
    onSuccess: (_, { taskId }) => {
      queryClient.invalidateQueries({ queryKey: [...TASKS_KEY, taskId] });
    },
  });
}

export function useDeleteAttachment() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ taskId, attachmentId }: { taskId: string; attachmentId: string }) =>
      apiClient.delete(`/tasks/${taskId}/attachments/${attachmentId}`),
    onSuccess: (_, { taskId }) => {
      queryClient.invalidateQueries({ queryKey: [...TASKS_KEY, taskId] });
    },
  });
}
