package com.en.edu.entity;


import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "reviews_entity")
@Data
@EqualsAndHashCode(callSuper = true)
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class ReviewEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @ManyToOne
    @JoinColumn(name ="user_id")
    private User user;

    @ManyToOne
    @JoinColumn(name = "course_id")
    private CourseEntity course;

    @Column(name = "rating_number")
    private Integer ratingNumber; // 1–5

    @Column(length = 20000)
    private String comment;

}
