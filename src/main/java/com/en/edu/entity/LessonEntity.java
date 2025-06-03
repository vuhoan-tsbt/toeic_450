package com.en.edu.entity;


import com.en.edu.utils.RoleEnum;
import jakarta.persistence.*;
import lombok.*;

@EqualsAndHashCode(callSuper = true)
@Entity
@Table(name = "lessons_entity")
@Data
public class LessonEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    private String title;

    @Enumerated(EnumType.STRING)
    private RoleEnum.ContentType contentType;

    private String videoUrl;

    @Column(length = 1000)
    private String textContent;

    @ManyToOne
    @JoinColumn(name = "section_id")
    private SectionEntity section;

    @Column(name = "order_number")
    private Integer orderNumber;
}
