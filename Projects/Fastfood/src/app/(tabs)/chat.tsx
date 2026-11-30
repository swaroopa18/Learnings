import { useChat } from '@/hooks/useChat';
import { useRouter } from 'expo-router';
import React from 'react';
import { FlatList, Text, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

const Chat = () => {
  const router = useRouter();
  const { state } = useChat();
  const { users, chatMessages } = state;

  return (
    <SafeAreaView edges={['top']} className="flex-1 bg-white">
      {/* Header */}
      <View className="px-5 pt-3 pb-4 border-b border-grey-100">
        <Text className="text-2xl font-bold text-dark-100">Messages</Text>
        <Text className="text-xs text-grey-500 mt-0.5">Your conversations with drivers & support</Text>
      </View>

      {/* Conversations List */}
      <FlatList
        data={users}
        keyExtractor={(item) => item.id}
        contentContainerClassName="p-4 gap-y-3"
        renderItem={({ item }) => {
          const userMessages = chatMessages[item.id] || [];
          const lastMessage = userMessages[userMessages.length - 1];

          return (
            <TouchableOpacity
              onPress={() =>
                router.push({
                  pathname: '/chat/[id]',
                  params: { id: item.id, name: item.name },
                })
              }
              activeOpacity={0.7}
              className="flex-row items-center p-3.5 bg-white border border-grey-100 rounded-2xl shadow-sm gap-x-3.5"
            >
              {/* Avatar Initial Circle */}
              <View className="size-12 rounded-full bg-primary/10 flex items-center justify-center">
                <Text className="text-lg font-bold text-primary">
                  {item.name.charAt(0).toUpperCase()}
                </Text>
              </View>

              {/* Chat Content */}
              <View className="flex-1 justify-center">
                <View className="flex-row items-center justify-between mb-1">
                  <Text className="text-base font-bold text-dark-100">{item.name}</Text>
                  {lastMessage && (
                    <Text className="text-[11px] text-grey-500 font-medium">{lastMessage.time}</Text>
                  )}
                </View>

                <Text
                  numberOfLines={1}
                  className={`text-sm ${
                    lastMessage ? 'text-grey-700' : 'text-grey-400 italic'
                  }`}
                >
                  {lastMessage ? lastMessage.content : 'No messages yet'}
                </Text>
              </View>
            </TouchableOpacity>
          );
        }}
        ListEmptyComponent={
          <View className="flex-1 items-center justify-center py-20">
            <Text className="text-base text-grey-500">No conversations available</Text>
          </View>
        }
      />
    </SafeAreaView>
  );
};

export default Chat;
