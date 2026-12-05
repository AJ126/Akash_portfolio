import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { About } from '../../models/portfolio.model';

@Component({
  selector: 'app-about',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './about.component.html',
})
export class AboutComponent {
  @Input({ required: true }) about!: About;
}
