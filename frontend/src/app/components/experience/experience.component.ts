import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { Experience } from '../../models/portfolio.model';

@Component({
  selector: 'app-experience',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './experience.component.html',
})
export class ExperienceComponent {
  @Input({ required: true }) entries!: Experience[];
}
