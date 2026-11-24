
import React from 'react';
import { View, Text, Dimensions } from 'react-native';
import Carousel from 'react-native-reanimated-carousel';

const { width } = Dimensions.get('window');

const data = [
  { id: 1, title: 'Slide 1' },
  { id: 2, title: 'Slide 2' },
  { id: 3, title: 'Slide 3' },
];

export default function App() {
  return (
    <View style={{ flex: 1, justifyContent: 'center' }}>
      <Carousel
        loop
        width={width}
        height={200}
        autoPlay
        data={data}
        scrollAnimationDuration={1000}
        renderItem={({ item }) => (
          <View
            style={{
              flex: 1,
              backgroundColor: '#4ECDC4',
              justifyContent: 'center',
              alignItems: 'center',
              marginHorizontal: 10,
              borderRadius: 15,
            }}
          >
            <Text style={{ fontSize: 24 }}>
              {item.title}
            </Text>
          </View>
        )}
      />
    </View>
  );
}
