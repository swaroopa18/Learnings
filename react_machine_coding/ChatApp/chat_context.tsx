
import React, {
  createContext,
  useContext,
  useEffect,
  useReducer,
  useRef,
  useCallback,
} from 'react';

export type User = {
  id: string;
  name: string;
};

export type Message = {
  id: string;
  userId: string;
  content: string;
  time: string;
};

type State = {
  users: User[];
  messages: Message[];
};

type Action =
  | { type: 'ADD_MESSAGE'; payload: Message }
  | { type: 'SET_USERS'; payload: User[] }
  | { type: 'SET_MESSAGES'; payload: Message[] };

const initialState: State = {
  users: [],
  messages: [],
};

function chatReducer(state: State, action: Action): State {
  switch (action.type) {
    case 'ADD_MESSAGE': {
      // Avoid duplicate messages when server echoes
      // a message already added optimistically.
      const exists = state.messages.some(
        m => m.id === action.payload.id
      );

      if (exists) return state;

      return {
        ...state,
        messages: [...state.messages, action.payload],
      };
    }

    case 'SET_USERS':
      return { ...state, users: action.payload };

    case 'SET_MESSAGES':
      return { ...state, messages: action.payload };

    default:
      return state;
  }
}

type ChatContextType = {
  state: State;
  sendMessage: (userId: string, content: string) => void;
};

const ChatContext = createContext<ChatContextType | null>(null);

// Replace with your actual WebSocket server address.
// For a physical device, use your computer's LAN IP,
// not localhost.
const WS_URL = 'ws://192.168.1.10:3000';

export function ChatProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [state, dispatch] = useReducer(
    chatReducer,
    initialState
  );

  const socketRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const socket = new WebSocket(WS_URL);
    socketRef.current = socket;

    socket.onopen = () => {
      console.log('WebSocket connected');
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        if (data.type === 'MESSAGE') {
          dispatch({
            type: 'ADD_MESSAGE',
            payload: data.payload,
          });
        }
      } catch (error) {
        console.log('Invalid WebSocket message', error);
      }
    };

    socket.onerror = (error) => {
      console.log('WebSocket error:', error);
    };

    socket.onclose = () => {
      console.log('WebSocket disconnected');
    };

    return () => {
      socket.close();
      socketRef.current = null;
    };
  }, []);

  const sendMessage = useCallback(
    (userId: string, content: string) => {
      const message: Message = {
        id: `${Date.now()}-${Math.random()}`,
        userId,
        content,
        time: new Date().toISOString(),
      };

      // Optimistic UI update
      dispatch({
        type: 'ADD_MESSAGE',
        payload: message,
      });

      // Send to server
      if (socketRef.current?.readyState === WebSocket.OPEN) {
        socketRef.current.send(
          JSON.stringify({
            type: 'MESSAGE',
            payload: message,
          })
        );
      } else {
        console.log('Socket is not connected');
      }
    },
    []
  );

  return (
    <ChatContext.Provider value={{ state, sendMessage }}>
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const context = useContext(ChatContext);

  if (!context) {
    throw new Error('useChat must be used inside ChatProvider');
  }

  return context;
}
