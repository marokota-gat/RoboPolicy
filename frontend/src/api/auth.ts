import axios from "axios";

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: "operatore" | "paziente";
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const params = new URLSearchParams();
  params.append("username", email);
  params.append("password", password);

  const res = await axios.post<LoginResponse>("/api/v1/auth/token", params, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return res.data;
}
