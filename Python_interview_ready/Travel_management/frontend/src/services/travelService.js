import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const getTravels = () => api.get("/travels");

export const getTravel = (id) => api.get(`/travels/${id}`);

export const createTravel = (data) =>
  api.post("/travels", data);

export const updateTravel = (id, data) =>
  api.put(`/travels/${id}`, data);

export const deleteTravel = (id) =>
  api.delete(`/travels/${id}`);