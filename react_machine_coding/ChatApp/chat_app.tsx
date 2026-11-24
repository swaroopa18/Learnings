import { StyleSheet, FlatList, View ,Text,TouchableWithoutFeedback, createContext, useReducer,useContext} from 'react-native';
import {SafeAreaView} from 'react-native-safe-area-context';
import { Stack, useLocalSearchParams, router } from 'expo-router';

type User = {
  id: string;
  name: string;
}

type Message = {
  userId: string;
  messageId: string;
  content: string;
  time: string;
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

type ChatContextType = {
  state: ChatState;
  dispatch: React.Dispatch<ChatAction>;
};

type ChatState = {
  users: User[],
  messages: Message[],
  chatMessages: Record<string, Message[]> 
}

const initialState: ChatState = {
    users: [], 
    messages: [],
    chatMessages: {}
}


const chatReducer = (
  state: ChatState,
  action: ChatAction
): ChatState => {

  const {type, payload} = action;

  switch(type){
    case 'ADD_MESSAGE':{
      const message = payload;
      return {
        ...state,
        messages: [...state.messages, message ],
        chatMessages: {
          ...state.chatMessages,
          [message.userId]:[
            ...(state.chatMessages[message.userId] || []),
            message
          ]
        },
        
      }
    }
    case 'DELETE_MESSAGE':{
      const message = payload;
      return {
        ...state,
        messages: state.messages.filter((m)=>m.messageId != message.messageId),
        chatMessages: {
          ...state.chatMessages,
          [message.userId]:[
            ...(state.chatMessages[message.userId] || []).filter((m)=>m.messageId != message.messageId),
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

const ChatProvider = ({children}:{children: React.ReactNode})=>{
  const [state, dispatch] = useReducer(chatReducer, initialState)

  return(
      <ChatContext.Provider value={{ state, dispatch }}>
        {children}
      </ChatContext.Provider>
  )

}

const useChat = ()=>{
  const context = useContext(ChatContext);

  if (!context){
    throw Error('Context not available')
  }
  return context
}

function ChatScreen() {
  const {id: userID} = useLocalSearchParams();
  const {state} = useChat();
  const { chatMessages} = state

  return (<FlatList 
  keyExtractor = {(item=>item.messageId)}
  data={chatMessages[userID] || []}
    renderItem={({item})=><View><Text>{item.content}</Text></View>}/>)

}

function ChatApp() {
  const {state} = useChat()

  const {users, chatMessages} = state

  return (
    <SafeAreaView>
      <FlatList  data={users} keyExtractor={(item) => item.id}  renderItem={({item, index})=>{
          const messages = chatMessages[item.id] || []

          const lastMessage = messages[messages.length - 1].content
      return(
        <View>
          <TouchableWithoutFeedback onPress={()=>router.push(`${item.id}/chat`)}>
            <Text>{item.name}</Text>
            <Text>{lastMessage? lastMessage : ' No messages yet'}</Text>
          </TouchableWithoutFeedback>
        </View>
      )
      }}/>
    </SafeAreaView>
  );
}


export default function RootLayout() {
  return (
    <ChatProvider>
      <Stack />
    </ChatProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    backgroundColor: '#ecf0f1',
    padding: 8,
  },
  paragraph: {
    margin: 24,
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
  },
});
