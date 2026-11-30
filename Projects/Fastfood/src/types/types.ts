export type User = {
  id: string;
  name: string;
  avatar?: string;
}

export type Message = {
  userId: string;
  messageId: string;
  content: string;
  time: string;
  isMe?: boolean;
}