
import { useFocusEffect } from 'expo-router';
import  { useState, useRef, useCallback } from 'react';
import {
  FlatList,
  Text,
  TextInput,
  View,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

const PAGE_SIZE = 20;
const TOTAL_MESSAGES = 500;

const Profile = () => {
  const [messages, setMessages] = useState(
    Array.from({ length: 100 }, (_, i) => `Message ${i + 1}`)
  );

  const [loading, setLoading] = useState(false);
  const loadingRef = useRef(false);
  const flatListRef = useRef<FlatList<string>>(null);

  // Load more messages
  const loadMore = useCallback(() => {
    if (loadingRef.current || messages.length >= TOTAL_MESSAGES) {
      return;
    }

    loadingRef.current = true;
    setLoading(true);

    // Simulate API pagination
    setTimeout(() => {
      setMessages(prev => {
        const start = prev.length;
        const end = Math.min(start + PAGE_SIZE, TOTAL_MESSAGES);

        const newMessages = Array.from(
          { length: end - start },
          (_, i) => `Message ${start + i + 1}`
        );

        return [...prev, ...newMessages];
      });

      loadingRef.current = false;
      setLoading(false);
    }, 1000);
  }, [messages.length]);

  const renderItem = useCallback(({ item, index }: { item: string; index: number }) => (
    <View
      style={{
        width: '50%',
        height: 60,
        padding: 8,
        backgroundColor: index % 2 === 0 ? 'red' : 'yellow',
      }}
    >
      <Text>{item}</Text>
    </View>
  ), []);

  useFocusEffect(
    useCallback(() => {
      flatListRef.current?.scrollToIndex({
        index: 1,
        animated: true,
      });
    }, [])
  );

  return (
    <SafeAreaView style={{ flex: 1 }}>
      <Text style={{ fontSize: 50, fontWeight: 'bold' }}>
        Profile
      </Text>

      <TextInput
        style={{
          height: 48,
          marginHorizontal: 16,
          marginVertical: 12,
          paddingHorizontal: 15,
          borderWidth: 1,
          borderColor: '#D1D5DB',
          borderRadius: 10,
        }}
        placeholder="Please enter"
        onChangeText={() => {
          flatListRef.current?.scrollToIndex({
            index: 5,
            animated: true,
          });
        }}
      />

      <FlatList
        ref={flatListRef}
        data={messages}
        renderItem={renderItem}
        keyExtractor={(item, index) => index.toString()}

        // Load more when approaching the bottom
        onEndReached={loadMore}
        onEndReachedThreshold={0.5}

        // Each row is 60 pixels high
        getItemLayout={(_, index) => ({
          length: 60,
          offset: 60 * Math.floor(index),
          index,
        })}

        ListFooterComponent={
          loading ? <ActivityIndicator size="large" /> : undefined
        }
      />
    </SafeAreaView>
  );
};

export default Profile;
