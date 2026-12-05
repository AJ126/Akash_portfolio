import { HttpErrorResponse } from '@angular/common/http';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Subject } from 'rxjs';
import { beforeEach, describe, expect, it, vi, type Mock } from 'vitest';
import { ContactComponent } from './contact.component';
import { PortfolioApiService } from '../../services/portfolio-api.service';
import type { ContactPayload, ContactResponse } from '../../services/portfolio-api.service';

describe('ContactComponent', () => {
  let response$: Subject<ContactResponse>;
  let fixture: ComponentFixture<ContactComponent>;
  let sendContact: Mock<(payload: ContactPayload) => Subject<ContactResponse>>;

  beforeEach(() => {
    response$ = new Subject<ContactResponse>();
    sendContact = vi.fn((_payload: ContactPayload) => response$);

    TestBed.configureTestingModule({
      imports: [ContactComponent],
      providers: [
        {
          provide: PortfolioApiService,
          useValue: { sendContact },
        },
      ],
    });

    fixture = TestBed.createComponent(ContactComponent);
    fixture.componentRef.setInput('email', 'hello@example.com');
    fixture.componentRef.setInput('phone', '8888120866');
    fixture.componentRef.setInput('socialLinks', [
      { label: 'GitHub', url: 'https://github.com/AJ126' },
      { label: 'LinkedIn', url: 'https://www.linkedin.com/in/jagtapakash/' },
    ]);
    fixture.detectChanges();
  });

  it('renders phone, email, and social profile links', () => {
    const root = fixture.nativeElement as HTMLElement;
    const links = root.querySelectorAll<HTMLAnchorElement>('a');
    const hrefs = Array.from(links, (link) => link.getAttribute('href'));

    expect(hrefs).toContain('mailto:hello@example.com');
    expect(hrefs).toContain('tel:8888120866');
    expect(hrefs).toContain('https://github.com/AJ126');
    expect(hrefs).toContain('https://www.linkedin.com/in/jagtapakash/');
  });

  it('marks invalid fields and does not send an incomplete message', () => {
    fixture.componentInstance.submit();
    fixture.detectChanges();

    expect(sendContact).not.toHaveBeenCalled();
    expect(fixture.nativeElement.textContent).toContain('Please enter your name.');
    expect(fixture.nativeElement.textContent).toContain('Write at least 10 characters');
  });

  it('shows pending state, then confirms success and resets the form', () => {
    const payload: ContactPayload = {
      name: 'Akash',
      email: 'akash@example.com',
      subject: 'Portfolio question',
      message: 'I would like to discuss a project.',
    };
    fixture.componentInstance.form.setValue(payload);
    fixture.componentInstance.submit();
    fixture.detectChanges();

    expect(sendContact).toHaveBeenCalledWith(payload);
    expect(fixture.nativeElement.querySelector('button').textContent).toContain('Sending');
    expect(fixture.nativeElement.querySelector('button').disabled).toBe(true);

    response$.next({ message: 'Thanks for reaching out.' });
    response$.complete();
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Thanks for reaching out.');
    expect(fixture.componentInstance.form.getRawValue()).toEqual({
      name: '',
      email: '',
      subject: '',
      message: '',
    });
    expect(fixture.nativeElement.querySelector('button').disabled).toBe(false);
  });

  it('shows server validation errors and allows retrying', () => {
    fixture.componentInstance.form.setValue({
      name: 'Akash',
      email: 'akash@example.com',
      subject: 'Portfolio question',
      message: 'I would like to discuss a project.',
    });
    fixture.componentInstance.submit();

    response$.error(
      new HttpErrorResponse({
        status: 400,
        error: { errors: { message: ['Message must be at least 10 characters.'] } },
      }),
    );
    fixture.detectChanges();

    expect(fixture.nativeElement.textContent).toContain('Message must be at least 10 characters.');
    expect(fixture.nativeElement.querySelector('.form-error')).not.toBeNull();
    expect(fixture.nativeElement.querySelector('button').disabled).toBe(false);
  });
});
