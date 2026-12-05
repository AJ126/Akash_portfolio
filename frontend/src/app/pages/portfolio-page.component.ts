import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';
import { AboutComponent } from '../components/about/about.component';
import { ContactComponent } from '../components/contact/contact.component';
import { ExperienceComponent } from '../components/experience/experience.component';
import { HeroComponent } from '../components/hero/hero.component';
import { ProjectsComponent } from '../components/projects/projects.component';
import { SkillsComponent } from '../components/skills/skills.component';
import { PortfolioContent } from '../models/portfolio.model';
import { PortfolioApiService } from '../services/portfolio-api.service';

@Component({
  selector: 'app-portfolio-page',
  standalone: true,
  imports: [
    HeroComponent,
    AboutComponent,
    SkillsComponent,
    ProjectsComponent,
    ExperienceComponent,
    ContactComponent,
  ],
  templateUrl: './portfolio-page.component.html',
  styleUrl: './portfolio-page.component.css',
})
export class PortfolioPageComponent implements OnInit {
  private readonly api = inject(PortfolioApiService);

  readonly content = signal<PortfolioContent | null>(null);
  readonly errorMessage = signal('');
  readonly currentYear = new Date().getFullYear();

  ngOnInit(): void {
    this.loadPortfolio();
  }

  loadPortfolio(): void {
    this.errorMessage.set('');
    this.api.getPortfolio().subscribe({
      next: (content) => this.content.set(content),
      error: (error: HttpErrorResponse) => {
        this.errorMessage.set(
          error.status === 0
            ? 'Could not connect to the portfolio API. Make sure the Django server is running.'
            : 'The portfolio could not be loaded. Please try again.',
        );
      },
    });
  }
}
