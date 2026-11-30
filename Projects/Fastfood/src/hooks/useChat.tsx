import type { Message, User } from "@/types/types";
import { createContext, useContext, useEffect, useReducer, useRef, useState } from "react";
import { AppState } from "react-native";

type ChatContextType = {
    state: ChatState;
    dispatch: React.Dispatch<ChatAction>;
    sendMessage: (content: string, recipientId: string) => void;
    isConnected: boolean;
};

type ChatState = {
    users: User[],
    messages: Message[],
    chatMessages: Record<string, Message[]>
}

type ChatAction =
    | {
        type: 'ADD_MESSAGE';
        payload: Message;
    }
    | {
        type: 'DELETE_MESSAGE';
        payload: Message;
    };


const initialState: ChatState = {
    users: [
        { id: '1', name: 'John Doe (Driver)' },
        { id: '2', name: 'Fastfood Support' },
        { id: '3', name: 'Burger Bistro' }
    ],
    messages: [],
    chatMessages: {
        '1': [
            { userId: '1', messageId: 'm1', content: 'Hi, I picked up your order!', time: '12:30 PM', isMe: false },
            { userId: '1', messageId: 'm2', content: 'Great, thank you! How long will it take?', time: '12:32 PM', isMe: true },
            { userId: '1', messageId: 'm3', content: 'About 10 minutes, almost there.', time: '12:33 PM', isMe: false }
        ],
        '2': [
            { userId: '2', messageId: 'm4', content: 'Hello! How can we help with your order today?', time: '11:15 AM', isMe: false }
        ],
        '3': [
            { userId: '3', messageId: 'm5', content: 'Your extra cheese burger is being prepared!', time: '10:45 AM', isMe: false }
        ]
    }
}

const chatReducer = (
    state: ChatState,
    action: ChatAction
): ChatState => {

    const { type, payload } = action;

    switch (type) {
        case 'ADD_MESSAGE': {
            const message = payload;
            return {
                ...state,
                messages: [...state.messages, message],
                chatMessages: {
                    ...state.chatMessages,
                    [message.userId]: [
                        ...(state.chatMessages[message.userId] || []),
                        message
                    ]
                },

            }
        }
        case 'DELETE_MESSAGE': {
            const message = payload;
            return {
                ...state,
                messages: state.messages.filter((m) => m.messageId != message.messageId),
                chatMessages: {
                    ...state.chatMessages,
                    [message.userId]: [
                        ...(state.chatMessages[message.userId] || []).filter((m) => m.messageId != message.messageId),
                    ]
                },
            }
        }
        default: {
            return state
        }
    }
}

const ChatContext = createContext<ChatContextType | null>(null);

// WebSocket URL: replace with your backend endpoint or environment variable
const DEFAULT_WS_URL = process.env.EXPO_PUBLIC_WS_URL || 'wss://echo.websocket.org';

export const ChatProvider = ({
    children,
}: {
    children: React.ReactNode;
}) => {
    const [state, dispatch] = useReducer(chatReducer, initialState);
    const [isConnected, setIsConnected] = useState(false);
    const wsRef = useRef<WebSocket | null>(null);
    const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

    // 1. Establish WebSocket connection with reconnection logic
    const connectWebSocket = () => {
        try {
            if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
                return;
            }

            console.log(`[WebSocket] Connecting to ${DEFAULT_WS_URL}...`);
            const ws = new WebSocket(DEFAULT_WS_URL);
            wsRef.current = ws;

            ws.onopen = () => {
                console.log('[WebSocket] Connection established successfully.');
                setIsConnected(true);
            };

            // 2. Handle incoming real-time messages from server
            ws.onmessage = (event) => {
                console.log('[WebSocket] Message received from server:', event.data);

                try {
                    const data = JSON.parse(event.data);

                    // Normalize incoming payload to our Message type
                    if (data && data.content && data.userId) {
                        const incomingMessage: Message = {
                            userId: data.userId,
                            messageId: data.messageId || Date.now().toString(),
                            content: data.content,
                            time: data.time || new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                            isMe: false, // Messages arriving from WebSocket are incoming
                        };

                        dispatch({
                            type: 'ADD_MESSAGE',
                            payload: incomingMessage,
                        });
                    }
                } catch {
                    // Non-JSON or plain text handling
                    console.log('[WebSocket] Non-JSON message received:', event.data);
                }
            };

            ws.onerror = (error: any) => {
                console.warn('[WebSocket] Error occurred:', error?.message || error);
            };

            ws.onclose = (event) => {
                console.log(`[WebSocket] Disconnected (code: ${event.code}). Scheduling reconnection in 3s...`);
                setIsConnected(false);
                wsRef.current = null;

                // Reconnect automatically if closed unexpectedly
                reconnectTimeoutRef.current = setTimeout(() => {
                    connectWebSocket();
                }, 3000);
            };
        } catch (error) {
            console.error('[WebSocket] Failed to initiate connection:', error);
            setIsConnected(false);
        }
    };

    // 3. Connect on mount and manage lifecycle with AppState (background/foreground)
    useEffect(() => {
        connectWebSocket();

        const subscription = AppState.addEventListener('change', (nextState) => {
            if (nextState === 'active') {
                console.log('[WebSocket] App returned to foreground, reconnecting if needed...');
                connectWebSocket();
            } else if (nextState === 'background') {
                console.log('[WebSocket] App went to background, disconnecting to save battery...');
                if (wsRef.current) {
                    wsRef.current.close();
                }
            }
        });

        return () => {
            subscription.remove();
            if (reconnectTimeoutRef.current) {
                clearTimeout(reconnectTimeoutRef.current);
            }
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, []);

    // 4. Send Message function: Optimistic update + Send to WebSocket
    const sendMessage = (content: string, recipientId: string) => {
        if (!content.trim() || !recipientId) return;

        const outgoingMessage: Message = {
            userId: recipientId,
            messageId: Date.now().toString(),
            content: content.trim(),
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            isMe: true,
        };

        // A. Optimistic UI update immediately
        dispatch({
            type: 'ADD_MESSAGE',
            payload: outgoingMessage,
        });

        // B. Send over WebSocket if open
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
            const payload = JSON.stringify({
                type: 'CHAT_MESSAGE',
                userId: recipientId,
                messageId: outgoingMessage.messageId,
                content: outgoingMessage.content,
                time: outgoingMessage.time,
            });

            console.log('[WebSocket] Sending payload:', payload);
            wsRef.current.send(payload);

            // Simulation Helper: If using echo.websocket.org (which echoes back our own payload),
            // trigger an automatic simulated reply after 1.5s so you can see live incoming messages!
            if (DEFAULT_WS_URL.includes('echo.websocket.org')) {
                setTimeout(() => {
                    const simulatedReplies = [
                        "Got your message! Let me check on that for you.",
                        "Understood, thanks for the update!",
                        "Sure thing, on it right away!",
                        "Thanks! Arriving shortly.",
                    ];
                    const randomReply = simulatedReplies[Math.floor(Math.random() * simulatedReplies.length)];

                    dispatch({
                        type: 'ADD_MESSAGE',
                        payload: {
                            userId: recipientId,
                            messageId: (Date.now() + 1).toString(),
                            content: randomReply,
                            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                            isMe: false,
                        },
                    });
                }, 1500);
            }
        } else {
            console.warn('[WebSocket] Cannot send: WebSocket is currently offline/closed.');
        }
    };

    return (
        <ChatContext.Provider value={{ state, dispatch, sendMessage, isConnected }}>
            {children}
        </ChatContext.Provider>
    );
};

export const useChat = () => {
    const context = useContext(ChatContext);

    if (!context) {
        throw Error('Context not available');
    }
    return context;
};
