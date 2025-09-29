import { LoginRequest, LoginResponse, User } from "./types";

export interface IAuthProvider {
  login(credentials: LoginRequest): Promise<LoginResponse>;
  logout(): Promise<void>;
  getUser(): User | null;
  isAuthenticated(): boolean;
  getSessionTimeRemaining?(): number;
  extendSession?(): void;
}

interface AuthSession {
  user: User;
  credentials: LoginRequest;
  expiresAt: number;
}

export class BasicAuthProvider implements IAuthProvider {
  private sessionKey = "auth_session";
  private sessionDuration = 24 * 60 * 60 * 1000; // 24 hours

  async login(credentials: LoginRequest): Promise<LoginResponse> {
    const { api } = await import("./api");
    const auth = btoa(`${credentials.username}:${credentials.password}`);

    const response = await api.post<LoginResponse>(
      "/auth/login",
      {},
      {
        headers: { Authorization: `Basic ${auth}` },
      }
    );

    const user: User = {
      username: response.data.username,
    };

    this.setSession({
      user,
      credentials,
      expiresAt: Date.now() + this.sessionDuration,
    });

    return response.data;
  }

  async logout(): Promise<void> {
    this.clearSession();
  }

  getUser(): User | null {
    const session = this.getValidSession();
    return session?.user || null;
  }

  isAuthenticated(): boolean {
    return !!this.getValidSession();
  }

  getSessionTimeRemaining(): number {
    const session = this.getValidSession();
    if (!session) return 0;
    return Math.max(0, session.expiresAt - Date.now());
  }

  extendSession(): void {
    const session = this.getValidSession();
    if (session) {
      session.expiresAt = Date.now() + this.sessionDuration;
      this.setSession(session);
    }
  }

  getCredentials(): LoginRequest | null {
    const session = this.getValidSession();
    return session?.credentials || null;
  }

  private getValidSession(): AuthSession | null {
    const sessionData = localStorage.getItem(this.sessionKey);
    if (!sessionData) return null;

    try {
      const session: AuthSession = JSON.parse(sessionData);
      if (Date.now() > session.expiresAt) {
        this.clearSession();
        return null;
      }
      return session;
    } catch {
      this.clearSession();
      return null;
    }
  }

  private setSession(session: AuthSession): void {
    localStorage.setItem(this.sessionKey, JSON.stringify(session));
  }

  private clearSession(): void {
    localStorage.removeItem(this.sessionKey);
  }
}

// Future JWT Auth Provider (not implemented, just example)
// export class JWTAuthProvider implements IAuthProvider {
//   async login(credentials: LoginRequest): Promise<LoginResponse> {
//     const response = await api.post('/auth/login', credentials);
//     localStorage.setItem('jwt_token', response.data.token);
//     return response.data;
//   }
//   async logout(): Promise<void> { localStorage.removeItem('jwt_token'); }
//   getUser(): User | null { /* decode JWT token */ }
//   isAuthenticated(): boolean { /* validate JWT token */ }
// }

// Auth service with pluggable providers
class AuthService {
  private provider: IAuthProvider;

  constructor(provider: IAuthProvider) {
    this.provider = provider;
  }

  async login(credentials: LoginRequest): Promise<LoginResponse> {
    return this.provider.login(credentials);
  }

  async logout(): Promise<void> {
    return this.provider.logout();
  }

  getUser(): User | null {
    return this.provider.getUser();
  }

  isAuthenticated(): boolean {
    return this.provider.isAuthenticated();
  }

  getSessionTimeRemaining(): number {
    return this.provider.getSessionTimeRemaining?.() || 0;
  }

  extendSession(): void {
    this.provider.extendSession?.();
  }

  getCredentials(): LoginRequest | null {
    return (this.provider as BasicAuthProvider).getCredentials?.() || null;
  }
}

// Export singleton with BasicAuth provider
export const authService = new AuthService(new BasicAuthProvider());

// Future: Switch providers easily
// export const authService = new AuthService(new JWTAuthProvider());
