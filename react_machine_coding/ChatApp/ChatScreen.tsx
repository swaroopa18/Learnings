import {useLocalSearchParams} from 'expo-router';
function ChatScreen() {
    const { id: userID } = useLocalSearchParams();
    const { state } = useChat();
    const { chatMessages } = state

    return (<FlatList
        keyExtractor={(item => item.messageId)}
        data={chatMessages[userID] || []}
        renderItem={({ item }) => <View><Text>{item.content}</Text></View>} />)

}