package com.en.edu.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.EqualsAndHashCode;

@EqualsAndHashCode(callSuper = true)
@Data
@Entity
@Table(name = "section")
public class SectionEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne
    @JoinColumn(name ="course_id")
    private CourseEntity course;

    @Column(name = "section_name")
    private String sectionName;

    @Column(name = "order_number")
    private Integer orderNumber;

}
