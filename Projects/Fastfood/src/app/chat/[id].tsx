import { useChat } from '@/hooks/useChat';
import { useLocalSearchParams, useRouter } from 'expo-router';
import React, { useState } from 'react';
import {
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

export default function ChatDetailScreen() {
  const router = useRouter();
  const { id, name } = useLocalSearchParams<{ id: string; name?: string }>();
  const { state, sendMessage, isConnected } = useChat();

  const [inputMessage, setInputMessage] = useState('');

  // Get messages for this specific user chat
  const messages = (id && state.chatMessages[id]) || [];

  // Inverted list displays newest messages at the bottom
  const reversedMessages = [...messages].reverse();

  const handleSendMessage = () => {
    if (!inputMessage.trim() || !id) return;
    sendMessage(inputMessage, id);
    setInputMessage('');
  };

  return (
    <SafeAreaView edges={['top', 'bottom']} className="flex-1 bg-white">
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        keyboardVerticalOffset={Platform.OS === 'ios' ? 10 : 0}
        className="flex-1"
      >
        {/* Header Bar */}
        <View className="flex-row items-center justify-between px-4 py-3 border-b border-grey-100 bg-white shadow-sm">
          <View className="flex-row items-center gap-x-3">
            <TouchableOpacity
              onPress={() => router.back()}
              className="size-10 rounded-full bg-grey-100 flex items-center justify-center"
              activeOpacity={0.7}
            >
              <Text className="text-lg font-bold text-dark-100">←</Text>
            </TouchableOpacity>

            <View className="size-10 rounded-full bg-primary/10 flex items-center justify-center">
              <Text className="text-base font-bold text-primary">
                {name ? name.charAt(0).toUpperCase() : 'U'}
              </Text>
            </View>

            <View>
              <Text className="text-base font-bold text-dark-100">
                {name || `Chat #${id}`}
              </Text>
              <View className="flex-row items-center gap-x-1.5 mt-0.5">
                <View className={`size-2 rounded-full ${isConnected ? 'bg-green' : 'bg-secondary'}`} />
                <Text className="text-xs text-grey-500 font-medium">
                  {isConnected ? 'Online' : 'Reconnecting...'}
                </Text>
              </View>
            </View>
          </View>
        </View>

        {/* Message Thread */}
        <FlatList
          data={reversedMessages}
          keyExtractor={(item) => item.messageId}
          inverted
          contentContainerClassName="p-4 gap-y-3"
          renderItem={({ item }) => {
            const isMe = item.isMe ?? false;
            return (
              <View className={`w-full flex-row ${isMe ? 'justify-end' : 'justify-start'}`}>
                <View
                  className={`max-w-[78%] px-4 py-3 rounded-2xl ${
                    isMe
                      ? 'bg-primary rounded-tr-none'
                      : 'bg-grey-100 rounded-tl-none'
                  }`}
                >
                  <Text
                    className={`text-sm leading-5 ${
                      isMe ? 'text-white' : 'text-dark-100'
                    }`}
                  >
                    {item.content}
                  </Text>
                  <Text
                    className={`text-[10px] mt-1 text-right ${
                      isMe ? 'text-white/70' : 'text-grey-500'
                    }`}
                  >
                    {item.time}
                  </Text>
                </View>
              </View>
            );
          }}
          ListEmptyComponent={
            <View className="flex-1 items-center justify-center py-20">
              <Text className="text-sm text-grey-500">No messages yet. Say hello!</Text>
            </View>
          }
        />

        {/* Message Input Bar */}
        <View className="flex-row items-center px-4 py-2 border-t border-grey-100 bg-white gap-x-2">
          <TextInput
            value={inputMessage}
            onChangeText={setInputMessage}
            placeholder="Type a message..."
            placeholderTextColor="#808080"
            className="flex-1 bg-smoke-100 px-4 py-3 rounded-full text-base text-dark-100"
            multiline={false}
            returnKeyType="send"
            onSubmitEditing={handleSendMessage}
          />
          <TouchableOpacity
            onPress={handleSendMessage}
            disabled={!inputMessage.trim()}
            className={`size-11 rounded-full flex items-center justify-center ${
              inputMessage.trim() ? 'bg-primary' : 'bg-grey-300'
            }`}
            activeOpacity={0.8}
          >
            <Text className="text-white font-bold text-base">↑</Text>
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
