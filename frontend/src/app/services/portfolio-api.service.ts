import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { PortfolioContent } from '../models/portfolio.model';

export interface ContactPayload {
  name: string;
  email: string;
  subject: string;
  message: string;
}

export interface ContactResponse {
  message: string;
}

@Injectable({ providedIn: 'root' })
export class PortfolioApiService {
  private readonly http = inject(HttpClient);
  private readonly apiUrl = 'https://akash-portfolio-ikhc6xtlg-aj-work.vercel.app';

  getPortfolio(): Observable<PortfolioContent> {
    return this.http.get<PortfolioContent>(`${this.apiUrl}/portfolio/`);
  }

  sendContact(payload: ContactPayload): Observable<ContactResponse> {
    return this.http.post<ContactResponse>(`${this.apiUrl}/contact/`, payload);
  }
}
