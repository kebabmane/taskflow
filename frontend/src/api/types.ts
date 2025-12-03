export type TaskStatus = 'todo' | 'in_progress' | 'completed';
export type TaskPriority = 'low' | 'medium' | 'high';
export type Theme = 'light' | 'dark';

export interface Attachment {
  attachment_id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  s3_key: string;
  thumbnail_key: string | null;
  uploaded_at: string;
}

export interface Task {
  task_id: string;
  user_id: string;
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  due_date: string | null;
  attachments: Attachment[];
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface TaskSummary {
  task_id: string;
  title: string;
  status: TaskStatus;
  priority: TaskPriority;
  due_date: string | null;
  attachment_count: number;
  created_at: string;
}

export interface TaskList {
  tasks: TaskSummary[];
  count: number;
}

export interface TaskCreate {
  title: string;
  description?: string;
  priority?: TaskPriority;
  due_date?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  priority?: TaskPriority;
  due_date?: string;
  status?: TaskStatus;
}

export interface UserProfile {
  user_id: string;
  email: string;
  display_name: string | null;
  created_at: string;
}

export interface UserPreferences {
  user_id: string;
  notification_enabled: boolean;
  theme: Theme;
  updated_at: string;
}

export interface UserPreferencesUpdate {
  notification_enabled?: boolean;
  theme?: Theme;
}

export interface UploadUrlRequest {
  filename: string;
  content_type: string;
  size_bytes: number;
}

export interface UploadUrlResponse {
  upload_url: string;
  attachment_id: string;
  s3_key: string;
}

export interface ConfirmUploadRequest {
  attachment_id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  s3_key: string;
}
