import { HttpErrorResponse } from '@angular/common/http';
import { Component, Input, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import type { SocialLink } from '../../models/portfolio.model';
import { PortfolioApiService } from '../../services/portfolio-api.service';

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './contact.component.html',
})
export class ContactComponent {
  @Input({ required: true }) email!: string;
  @Input({ required: true }) phone!: string;
  @Input({ required: true }) socialLinks!: SocialLink[];

  private readonly fb = inject(FormBuilder);
  private readonly api = inject(PortfolioApiService);
  readonly form = this.fb.nonNullable.group({
    name: ['', [Validators.required, Validators.maxLength(100)]],
    email: ['', [Validators.required, Validators.email]],
    subject: ['', [Validators.required, Validators.maxLength(150)]],
    message: ['', [Validators.required, Validators.minLength(10), Validators.maxLength(5000)]],
  });
  readonly sending = signal(false);
  readonly feedback = signal('');
  readonly hasError = signal(false);

  submit(): void {
    this.form.markAllAsTouched();
    if (this.form.invalid || this.sending()) return;

    this.sending.set(true);
    this.feedback.set('');
    this.hasError.set(false);
    this.api.sendContact(this.form.getRawValue()).subscribe({
      next: (response) => {
        this.feedback.set(response.message);
        this.form.reset();
        this.sending.set(false);
      },
      error: (error: HttpErrorResponse) => {
        this.feedback.set(this.getErrorMessage(error));
        this.hasError.set(true);
        this.sending.set(false);
      },
    });
  }

  private getErrorMessage(error: HttpErrorResponse): string {
    if (error.status === 0) return 'Could not reach the server. Please try again in a moment.';
    const body = error.error as { message?: string; errors?: Record<string, string[]> } | null;
    if (body?.errors) {
      return Object.values(body.errors).flat().join(' ');
    }
    return body?.message ?? 'Your message could not be sent. Please try again.';
  }
}
