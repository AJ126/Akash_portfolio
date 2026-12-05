import { CommonModule } from '@angular/common';
import { Component, Input } from '@angular/core';
import { SkillGroup } from '../../models/portfolio.model';

@Component({
  selector: 'app-skills',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './skills.component.html',
})
export class SkillsComponent {
  @Input({ required: true }) groups!: SkillGroup[];
}
