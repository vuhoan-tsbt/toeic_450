package com.en.edu.repository;

import com.en.edu.entity.LessonEntity;
import com.en.edu.model.dto.LessonAdminDto;
import com.en.edu.utils.RoleEnum;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

@Repository
public interface LessonRepository extends JpaRepository<LessonEntity, Integer> {

    @Query("select new com.en.edu.model.dto.LessonAdminDto(le.id" +
            ", le.title" +
            ", le.contentType" +
            ", le.videoUrl" +
            ", le.textContent" +
            ", le.orderNumber) from LessonEntity le " +
            "where (:title is null or lower(le.title) like lower(concat('%', :title, '%')))" +
            "and (:contenType is null or le.contentType = :contenType)")
    Page<LessonAdminDto> getListLesson(Pageable page, String title, RoleEnum.ContentType contentType);

}
