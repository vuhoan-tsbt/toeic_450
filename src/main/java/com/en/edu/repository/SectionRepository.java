package com.en.edu.repository;

import com.en.edu.entity.SectionEntity;
import com.en.edu.model.dto.SectionListDto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

@Repository
public interface SectionRepository extends JpaRepository<SectionEntity, Integer> {

    @Query(value = "select new com.en.edu.model.dto.SectionListDto(" +
            "sc.id" +
            ", sc.sectionName" +
            ", sc.orderNumber) from SectionEntity sc " +
            "where (:sectionName is null or lower(sc.sectionName) like lower(concat('%', :sectionName, '%')))")
    Page<SectionListDto> getListSections(Pageable pageable, String sectionName);

}
