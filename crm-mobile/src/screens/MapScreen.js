import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, Dimensions, Alert} from 'react-native';
import MapView, {Marker} from 'react-native-maps';
import * as Location from 'expo-location';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const MapScreen = () => {
  const [location, setLocation] = useState(null);
  const [customers, setCustomers] = useState([]);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    (async () => {
      let {status} = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        setErrorMsg('需要位置权限');
        return;
      }

      let location = await Location.getCurrentPositionAsync({});
      setLocation(location);
    })();

    fetchCustomers();
  }, []);

  const fetchCustomers = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/customer`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 100}
      });
      if (response.data.code === 200) {
        setCustomers(response.data.data.items || []);
      }
    } catch (error) {
      console.error('获取客户位置失败', error);
    }
  };

  const handleMarkerPress = (customer) => {
    Alert.alert(customer.company_name, `${customer.address}\n${customer.contact_person}\n${customer.phone}`);
  };

  if (!location) {
    return (
      <View style={styles.loadingContainer}>
        <Text>正在获取位置...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <MapView
        style={styles.map}
        initialRegion={{
          latitude: location.coords.latitude,
          longitude: location.coords.longitude,
          latitudeDelta: 0.0922,
          longitudeDelta: 0.0421,
        }}
        showsUserLocation
        showsMyLocationButton>
        {customers.map((customer) => (
          customer.latitude && customer.longitude ? (
            <Marker
              key={customer.id}
              coordinate={{
                latitude: customer.latitude,
                longitude: customer.longitude,
              }}
              title={customer.company_name}
              description={customer.address}
              onPress={() => handleMarkerPress(customer)}
            />
          ) : null
        ))}
      </MapView>
      <View style={styles.legend}>
        <Text style={styles.legendText}>客户分布地图</Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  map: {
    width: Dimensions.get('window').width,
    height: Dimensions.get('window').height,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  legend: {
    position: 'absolute',
    bottom: 20,
    left: 20,
    right: 20,
    backgroundColor: 'rgba(255,255,255,0.9)',
    padding: 10,
    borderRadius: 10,
  },
  legendText: {
    textAlign: 'center',
    fontSize: 14,
    color: '#666',
  },
});

export default MapScreen;
